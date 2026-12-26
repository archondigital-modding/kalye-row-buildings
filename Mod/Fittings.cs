// The game's own rooftop and wall parts, and lights, put at the places listed in Data/buildings.json.
// Those places are metres from the middle of the lot as drawn in Blender: x to the right, y to the back, z up, turn counterclockwise
// from above, 0 = facing the street. In the game a building faces +z, so a place is (-x, z, -y).
using System;
using System.Collections.Generic;
using System.Linq;
using Game.Prefabs;
using Game.Prefabs.Effects;
using Newtonsoft.Json.Linq;
using Unity.Mathematics;
using Color = UnityEngine.Color;

namespace Kalye
{
    internal sealed class Fittings
    {
        /// <summary>Copied for all our lights: a round lamp that the game switches off by day.</summary>
        private const string LampModel = "ParkLightSource04";

        private static readonly Dictionary<string, (string name, Color color, float range, float lux, float at)> Lamps = new Dictionary<string, (string, Color, float, float, float)>
        {
            // lux at so many metres
            ["light_shop"] = ("Kalye Light Shop", new Color(1f, 0.80f, 0.55f), 8f, 10f, 4f),
            ["light_facade"] = ("Kalye Light Facade", new Color(1f, 0.74f, 0.46f), 7f, 10f, 3f),
            ["light_alley"] = ("Kalye Light Alley", new Color(0.88f, 0.94f, 1f), 6f, 10f, 2f),
            ["light_neon_red"] = ("Kalye Light Neon Red", new Color(1f, 0.10f, 0.08f), 11f, 10f, 5f),
            ["light_neon_pink"] = ("Kalye Light Neon Pink", new Color(1f, 0.18f, 0.55f), 11f, 10f, 5f),
            ["light_neon_amber"] = ("Kalye Light Neon Amber", new Color(1f, 0.48f, 0.08f), 11f, 10f, 5f),
            ["light_neon_green"] = ("Kalye Light Neon Green", new Color(0.12f, 1f, 0.32f), 11f, 10f, 5f),
        };

        private readonly PrefabSystem _prefabs;
        private readonly Dictionary<string, StaticObjectPrefab> _parts = new Dictionary<string, StaticObjectPrefab>(StringComparer.Ordinal);
        private readonly Dictionary<string, EffectPrefab> _lamps = new Dictionary<string, EffectPrefab>(StringComparer.Ordinal);
        private readonly EffectPrefab _model;
        private readonly HashSet<string> _missing = new HashSet<string>(StringComparer.Ordinal);

        public Fittings(PrefabSystem prefabs, List<PrefabBase> all)
        {
            _prefabs = prefabs;
            foreach (var p in all.OfType<StaticObjectPrefab>()) if (p.isBuiltin && !(p is BuildingPrefab)) _parts[p.name] = p;
            _model = all.OfType<EffectPrefab>().FirstOrDefault(p => p.isBuiltin && p.name == LampModel);
            if (_model == null) Mod.Log.Warn($"Kalye: the game has no '{LampModel}' any more, so there are no lights on the street.");
        }

        private static readonly string[] Needed = { "CommercialACMachineRoofRandom01", "CommercialACVentRoofRandom01", "ACMachineRoof01", "SolarPanelMedium02", "AntennaRoofRandom01", "SatelliteDishRoofRandom01", "Tank01", "FireEscapeBottom01", "FireEscapeMiddle01", "FireEscapeTop01", "JunkCar01", "TrashContainerEmpty01" };
        public bool Complete => _model != null && Needed.All(n => Find(n, out _));

        public ObjectSubObjectInfo[] Props(JArray mounts, int floors, int width, int seed)
        {
            var list = new List<ObjectSubObjectInfo>();
            void Put(string name, JToken m, float up = 0f, float outward = 0f)
            {
                if (!Find(name, out var part)) { if (_missing.Add(name)) Mod.Log.Warn($"Kalye: the game has no '{name}' any more"); return; }
                var at = Place(m); at.y += up; at += math.mul(Turn(m), new float3(0f, 0f, outward));
                list.Add(new ObjectSubObjectInfo { m_Object = part, m_Position = at, m_Rotation = Turn(m), m_ParentMesh = 0, m_GroupIndex = list.Count + 1, m_Probability = 100 });
            }
            foreach (var m in mounts)
                switch ((string)m[0])
                {
                    case "hvac": Put(width > 1 ? "CommercialACMachineRoofRandom01" : "CommercialACVentRoofRandom01", m); break;
                    case "aircon": Put("ACMachineRoof01", m, 0.05f, 0.32f); break;
                    case "solar": Put("SolarPanelMedium02", m); break;
                    case "antenna": Put(list.Count % 2 == 0 ? "AntennaRoofRandom01" : "SatelliteDishRoofRandom01", m); break;
                    case "water_tank": Put("Tank01", m); break;
                    case "junk_car": Put("JunkCar0" + (1 + Pick(m, seed, 4)), m); break;
                    case "dumpster": Put("TrashContainerEmpty0" + (1 + Pick(m, seed, 4)), m); break;
                    case "junk_pile": Put("JunkPile0" + (1 + Pick(m, seed, 3)), m); break;
                    case "trash_bags": Put("Trashbag0" + (1 + Pick(m, seed, 4)), m); break;
                    case "decal_tag": case "decal_crack": case "decal_damp": case "decal_vine":
                        var worn = Decal((string)m[0], m, seed);
                        if (worn != null) { worn.m_GroupIndex = list.Count + 1; list.Add(worn); }
                        break;
                    case "fire_escape":
                        // One section of 3 m per floor, like our floors; it starts on the first floor above the shop.
                        for (int f = 2; f <= floors; f++) Put(f == 2 ? "FireEscapeBottom01" : f == floors ? "FireEscapeTop01" : "FireEscapeMiddle01", m, (f - 2) * 3f);
                        break;
                }
            return list.ToArray();
        }

        private static int Pick(JToken m, int seed, int of) => (int)(((uint)seed * 2654435761u ^ (uint)math.round(math.abs((float)m[1]) * 70f + math.abs((float)m[2]) * 130f + (float)m[3] * 50f) * 40503u) % 65521u % (uint)of);

        // ── Decal packs ──
        // Used when the player has them, never needed and never included: RealVision Decals by Miguel Rita, Cracks and Damage, Stains and Leakage.
        // They are made to lie on the ground and shine down; here they are stood up against a wall.
        private static readonly Dictionary<string, string[]> Worn = new Dictionary<string, string[]>
        {
            ["decal_tag"] = new[] { RealVision + "Graff - 01 Decal", RealVision + "Graff - 02 Decal", RealVision + "Graff - 03 Decal", RealVision + "Graff - 04 Decal", RealVision + "Graff - 05 Decal", RealVision + "Graff - 06 Decal" },
            ["decal_crack"] = new[] { RealVision + "Texture37 - Road Crack Decal", RealVision + "Texture38 - Road Crack Decal", RealVision + "Texture96 - Road Damage Decal", RealVision + "Texture97 - Road Damage Decal", RealVision + "Texture139 - Road Damage Decal",
                Cracks + "Crack - Medium 1 Decal", Cracks + "Crack - Medium 2 Decal", Cracks + "Crack - Medium 3 Decal", Cracks + "Crack - Small 1 Decal", Cracks + "Crack - Small 3 Decal", Cracks + "Crack - Small 5 Decal" },
            ["decal_damp"] = new[] { RealVision + "Texture147 - Muddy Stain Decal", Stains + "Leakage 1 - Large Decal", Stains + "Leakage 2 - Large Decal", Stains + "Leakage 1 - Small Decal", Stains + "Leakage 2 - Small Decal" },
            ["decal_vine"] = new[] { RealVision + "Texture169 - Wall Plant Decal", RealVision + "Texture170 - Wall Plant Decal", RealVision + "Texture171 - Wall Plant Decal", RealVision + "Texture172 - Wall Plant Decal", RealVision + "Texture173 - Wall Plant Decal", RealVision + "Texture174 - Wall Plant Decal" },
        };
        private const string RealVision = "RealVision Decals Ground ", Cracks = "Cracks and Damage Decal Pack RoadAssets ", Stains = "Stains and Leakage Decal Pack Stains ";
        private readonly Dictionary<string, List<(StaticObjectPrefab part, float3 size)>> _worn = new Dictionary<string, List<(StaticObjectPrefab, float3)>>(StringComparer.Ordinal);

        public bool HasDecals => Worn.Keys.Any(k => Installed(k).Count > 0);
        public string Decals => string.Join("; ", Worn.Keys.Select(k => $"{k.Substring(6)} {Installed(k).Count} of {Worn[k].Length} [{string.Join(" ", Installed(k).Select(d => $"{d.size.x:0.#}x{d.size.z:0.#}x{d.size.y:0.#}"))}]"));

        /// <summary>Those the player has, that stick to buildings.</summary>
        private List<(StaticObjectPrefab part, float3 size)> Installed(string kind)
        {
            if (_worn.TryGetValue(kind, out var list)) return list;
            list = new List<(StaticObjectPrefab, float3)>();
            foreach (string name in Worn[kind])
            {
                if (!Find(name, out var part) || part.m_Meshes == null || part.m_Meshes.Length == 0 || !(part.m_Meshes[0].m_Mesh is RenderPrefab mesh)) continue;
                if (mesh.TryGet<DecalProperties>(out var d) && (d.m_LayerMask & Game.Rendering.DecalLayers.Buildings) == 0) continue;
                list.Add((part, mesh.bounds.max - mesh.bounds.min));
            }
            return _worn[kind] = list;
        }

        /// <summary>One that fits the stretch of wall, or none. Cracks may also run upwards.</summary>
        private ObjectSubObjectInfo Decal(string kind, JToken m, int seed)
        {
            float w = (float)m[5] + 0.4f, h = (float)m[6] + 0.4f; bool turns = kind == "decal_crack";
            var fit = Installed(kind).Where(d => d.size.x <= w && d.size.z <= h || turns && d.size.z <= w && d.size.x <= h).ToList();
            if (fit.Count == 0) return null;
            float most = fit.Max(d => d.size.x * d.size.z);   // a hairline on a wall of 100 square metres is lost
            fit.RemoveAll(d => d.size.x * d.size.z < most * 0.3f);
            var pick = fit[Pick(m, seed, fit.Count)]; bool upright = pick.size.x > w || pick.size.z > h;
            float3 out_ = math.mul(Turn(m), new float3(0f, 0f, 1f)), up = new float3(0f, 1f, 0f);
            // Its picture lies in x and z and shines down along y: y goes out of the wall, z up the wall.
            return new ObjectSubObjectInfo { m_Object = pick.part, m_Position = Place(m), m_Rotation = quaternion.LookRotation(upright ? math.cross(out_, up) : up, out_), m_ParentMesh = 0, m_Probability = 100 };
        }

        /// <summary>By name as well: parts that are switched off while the game starts are not in the list.</summary>
        private bool Find(string name, out StaticObjectPrefab part)
        {
            if (_parts.TryGetValue(name, out part)) return true;
            if (!_prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), name), out var p) || !(p is StaticObjectPrefab found)) return false;
            _parts[name] = part = found;
            return true;
        }

        public List<EffectSource.EffectSettings> Lights(JArray mounts)
        {
            var list = new List<EffectSource.EffectSettings>(); bool alley = false;
            foreach (var m in mounts)
            {
                string kind = (string)m[0];
                if (kind == "light_alley") { if (alley) continue; alley = true; }   // many lights close together flicker
                var lamp = Lamp(kind);
                if (lamp != null) list.Add(new EffectSource.EffectSettings { m_Effect = lamp, m_PositionOffset = Place(m), m_Rotation = quaternion.identity, m_Scale = new float3(1f), m_Intensity = 1f, m_ParentMesh = 0, m_AnimationIndex = -1 });
            }
            return list;
        }

        private EffectPrefab Lamp(string kind)
        {
            if (_model == null || !Lamps.TryGetValue(kind, out var l)) return null;
            if (_lamps.TryGetValue(kind, out var done)) return done;
            if (!(_prefabs.TryGetPrefab(new PrefabID(nameof(EffectPrefab), l.name), out var old) && old is EffectPrefab lamp))
            {
                lamp = (EffectPrefab)_model.Clone(l.name);
                lamp.Remove<ObsoleteIdentifiers>();
                var e = lamp.GetComponent<LightEffect>();
                e.m_Color = l.color; e.m_Range = l.range; e.m_LuxAtDistance = l.at;
                e.m_LightIntensity = new LightIntensity { m_Intensity = l.lux, m_LightUnit = Game.Rendering.LightUnit.Lux }; e.m_LightUnit = Game.Rendering.LightUnit.Lux; e.m_Intensity = l.lux;
                if (!_prefabs.AddPrefab(lamp)) throw new InvalidOperationException("the game refused " + l.name);
            }
            return _lamps[kind] = lamp;
        }

        internal static float3 Place(JToken m) => new float3(-(float)m[1], (float)m[3], -(float)m[2]);
        internal static quaternion Turn(JToken m) => quaternion.RotateY(math.radians(-(float)m[4]));
    }
}
