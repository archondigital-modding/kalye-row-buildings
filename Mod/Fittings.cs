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

        public ObjectSubObjectInfo[] Props(JArray mounts, int floors, int width)
        {
            var list = new List<ObjectSubObjectInfo>();
            void Put(string name, JToken m, float up = 0f, float outward = 0f)
            {
                if (!_parts.TryGetValue(name, out var part)) { if (_missing.Add(name)) Mod.Log.Warn($"Kalye: the game has no '{name}' any more"); return; }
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
                    case "fire_escape":
                        // One section of 3 m per floor, like our floors; it starts on the first floor above the shop.
                        for (int f = 2; f <= floors; f++) Put(f == 2 ? "FireEscapeBottom01" : f == floors ? "FireEscapeTop01" : "FireEscapeMiddle01", m, (f - 2) * 3f);
                        break;
                }
            return list.ToArray();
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
