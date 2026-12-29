// The game's own rooftop and wall parts, and lights, put at the places listed in Data/buildings.json.
// Those places are metres from the middle of the lot as drawn in Blender: x to the right, y to the back, z up, turn counterclockwise
// from above, 0 = facing the street. In the game a building faces +z, so a place is (-x, z, -y).
using System;
using System.Collections.Generic;
using System.Linq;
using Colossal.Mathematics;
using Game.Prefabs;
using Game.Prefabs.Effects;
using Newtonsoft.Json.Linq;
using Unity.Mathematics;
using UnityEngine;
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
            ["light_white"] = ("Kalye Light White", new Color(1f, 0.90f, 0.86f), 9f, 10f, 4f),
            ["light_neon_teal"] = ("Kalye Light Neon Teal", new Color(0.10f, 1f, 0.85f), 11f, 10f, 5f),
            ["light_neon_green"] = ("Kalye Light Neon Green", new Color(0.12f, 1f, 0.32f), 11f, 10f, 5f),
        };

        private readonly List<MarkerObjectPrefab> _markers;
        private readonly PrefabSystem _prefabs;
        private readonly Dictionary<string, StaticObjectPrefab> _parts = new Dictionary<string, StaticObjectPrefab>(StringComparer.Ordinal);
        private readonly Dictionary<string, EffectPrefab> _lamps = new Dictionary<string, EffectPrefab>(StringComparer.Ordinal);
        private readonly EffectPrefab _model;
        private readonly HashSet<string> _missing = new HashSet<string>(StringComparer.Ordinal);

        public Fittings(PrefabSystem prefabs, List<PrefabBase> all)
        {
            _prefabs = prefabs;
            _markers = all.OfType<MarkerObjectPrefab>().Where(p => p.isBuiltin).ToList();
            foreach (var p in all.OfType<StaticObjectPrefab>()) 
            {
                if (p is BuildingPrefab) continue;
                if (p.isBuiltin) _parts[p.name] = p;
                else if (p.name.EndsWith(" Decal", StringComparison.Ordinal)) _decals.Add(p);
            }
            _model = all.OfType<EffectPrefab>().FirstOrDefault(p => p.isBuiltin && p.name == LampModel);
            if (_model == null) Mod.Log.Warn($"Kalye: the game has no '{LampModel}' any more, so there are no lights on the street.");
        }

        private static readonly string[] Needed = { "CommercialACMachineRoofRandom01", "CommercialACVentRoofRandom01", "ACMachineRoof01", "SolarPanelMedium02", "AntennaRoofRandom01", "SatelliteDishRoofRandom01", "Tank01", "FireEscapeBottom01", "FireEscapeMiddle01", "FireEscapeTop01", Bay, "TrashContainerEmpty01", LargeFrame, HugeFrame, TallFrame, WallFrame };
        public bool Complete => _model != null && BoardsReady && Needed.All(n => Find(n, out _));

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
                    case string board when board.StartsWith("billboard_", StringComparison.Ordinal): Put(Board(board), m); break;
                    case "junk_car": Put("JunkCar0" + (1 + Pick(m, seed, 4)), m); break;
                    case "dumpster": Put("TrashContainerEmpty0" + (1 + Pick(m, seed, 4)), m); break;
                    case "junk_pile": Put("JunkPile0" + (1 + Pick(m, seed, 3)), m); break;
                    case "trash_bags": Put("Trashbag0" + (1 + Pick(m, seed, 4)), m); break;
                    // Real plants. A different one every time: the game rolls the wide ones itself, the slim ones for balconies are mixed here.
                    case "pot": if (Pot(false, Pick(m, seed, 5)) is string slim) Put(slim, m); break;
                    case "pot_big": if (Pot(true, Pick(m, seed, 5)) is string wide) Put(wide, m); break;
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

        // ── Billboards ──
        // With Karatula there: its ads and movies. Without it: the game's own frames, with whatever they advertise.
        private const string LargeFrame = "BillboardLarge01", HugeFrame = "BillboardHuge02", TallFrame = "BillboardHuge01", WallFrame = "BillboardWallHuge01";
        private static readonly Dictionary<string, (string size, string frame)> Frames = new Dictionary<string, (string, string)> { ["large"] = ("Large", LargeFrame), ["huge"] = ("Huge", HugeFrame), ["tall"] = ("Tall", TallFrame), ["wallhuge"] = ("WallHuge", WallFrame) };

        /// <summary>"billboard_huge_any": the size, then what is on it; "movie" is any of Karatula's film posters, "ad" is the game's own on purpose.</summary>
        private string Board(string kind)
        {
            var k = kind.Split('_'); var (size, frame) = Frames[k[1]]; if (k[2] == "ad") return frame;
            string name = k[2] == "movie" ? "Karatula AnyMovie" + size : "Karatula " + (k[2] == "truth" || k[2] == "bridge" ? "Malabanan" : "") + char.ToUpperInvariant(k[2][0]) + k[2].Substring(1) + (size == "Large" && k[2] != "any" ? "" : size);
            if (!_prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), name), out var p) || !(p is StaticObjectPrefab board)) return frame;
            _parts[name] = board; return name;
        }

        /// <summary>Karatula is not installed, or has made its billboards.</summary>
        private bool BoardsReady => !AppDomain.CurrentDomain.GetAssemblies().Any(a => a.GetName().Name == "Karatula") || _prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), "Karatula AnyLarge"), out _);

        private static int Pick(JToken m, int seed, int of) => (int)(((uint)seed * 2654435761u ^ (uint)math.round(math.abs((float)m[1]) * 70f + math.abs((float)m[2]) * 130f + (float)m[3] * 50f) * 40503u) % 65521u % (uint)of);

        private string[] _slim, _wide;
        private string Pot(bool wide, int roll)
        {
            if (_slim == null)
            {
                string Bare(string n) => new string(n.Where(char.IsLetterOrDigit).ToArray()).ToLowerInvariant();
                var pots = _parts.Keys.Where(k => { string b = Bare(k); return b.StartsWith("flowerpot") || b.StartsWith("plantpot") || b.Contains("pot") && b.Contains("random") && !b.Contains("spot"); }).OrderBy(k => k, StringComparer.Ordinal).ToArray();
                _slim = pots.Where(k => k.EndsWith("02")).ToArray(); _wide = pots.Where(k => !k.EndsWith("02")).ToArray();
                Mod.Log.Info("Kalye: the game's plants: " + (pots.Length == 0 ? "none found" : string.Join(", ", pots)));
            }
            var from = wide && _wide.Length > 0 ? _wide : _slim; return from.Length == 0 ? null : from[roll % from.Length];
        }

        // ── Parking ──
        // As the game's own houses do it: its parking bays, and an invisible path for cars that ends just short of the road and finds it by itself.
        private const string Bay = "ParkingLotDecal01", CarPath = "Invisible Car Path - 1xTwoway", OnFoot = "Walking Area", FootAccess = "Pedestrian Access Location";

        /// <summary>One bay per car, 2.9 by 5.9 m. Unturned, a car comes in from the back.</summary>
        public IEnumerable<ObjectSubObjectInfo> Bays(JObject cars, int before)
        {
            if (!Find(Bay, out var bay) || Net == null) { Mod.Log.Warn("Kalye: the game's parking bays or car paths are gone, so nobody can park."); yield break; }
            foreach (var s in cars["slots"])
                yield return new ObjectSubObjectInfo { m_Object = bay, m_Position = new float3(-(float)s[0], 0f, -(float)s[1]), m_Rotation = quaternion.RotateY(math.radians((float)s[2])), m_ParentMesh = -1, m_GroupIndex = ++before, m_Probability = 100 };
            if (cars["dock"] != null)
            {
                if (Dock != null) yield return new ObjectSubObjectInfo { m_Object = Dock, m_Position = new float3(-(float)cars["dock"][0], 0f, -(float)cars["dock"][1]), m_Rotation = quaternion.identity, m_ParentMesh = -1, m_GroupIndex = ++before, m_Probability = 100 };
                else Mod.Log.Warn("Kalye: the game has no marker for loading goods from a road, so lorries come to the front door.");
            }
            if (_prefabs.TryGetPrefab(new PrefabID(nameof(MarkerObjectPrefab), FootAccess), out var door) && door is ObjectPrefab access)
                yield return new ObjectSubObjectInfo { m_Object = access, m_Position = new float3(-(float)cars["x"], 0f, (float?)cars["foot"] ?? 15.5f), m_Rotation = quaternion.identity, m_ParentMesh = -1, m_GroupIndex = ++before, m_Probability = 100 };
            if (cars["discoveryEntry"] != null)
                foreach (var extra in DiscoveryMarkers(cars, before)) yield return extra;
        }

        /// <summary>The game's own marker for a place where lorries load and unload. Only vehicles that carry goods are sent there; the game ties it to the nearest road.</summary>
        private ObjectPrefab _dock; private bool _dockTried;
        private ObjectPrefab Dock
        {
            get
            {
                if (_dockTried) return _dock;
                _dockTried = true;
                _dock = _markers.Where(p => p.TryGet<Game.Prefabs.SpawnLocation>(out var s) && s.m_ConnectionType == Game.Prefabs.RouteConnectionType.Cargo && (s.m_RoadTypes & Game.Net.RoadTypes.Car) != 0 && !s.m_RequireAuthorization).OrderBy(p => p.name, StringComparer.Ordinal).FirstOrDefault();
                if (_dock != null) Mod.Log.Info($"Kalye: lorries are sent to '{_dock.name}'.");
                return _dock;
            }
        }

        // Discovery only. Draw-space x is mirrored on import; negative data y is positive world-local z.
        // The original surface layout remains the source of truth for every other building.
        private const int ClubCapacity = 200;
        private const float RampX = 14.5f;
        private MarkerObjectPrefab _clubMarker;

        public JObject DiscoveryParking(JObject original)
        {
            if (original == null) return null;
            var plan = (JObject)original.DeepClone();
            if (!(plan["slots"] is JArray bays) || !(plan["paths"] is JArray paths) || paths.Count != 2 || bays.Count != 30 ||
                math.abs((float)paths[1][1] - 7.87f) > 0.01f || math.abs((float)paths[1][3] - 7.87f) > 0.01f ||
                (int)paths[1][4] != 1 || (int)paths[1][5] != 3)
            {
                Mod.Log.Warn("Kalye Discovery: unexpected parking layout. Keeping original paths; do not use with the VIP ramp mesh.");
                return original;
            }
            var removed = bays.Where(s => math.abs((float)s[1] - 3.05f) < 0.01f && math.abs((float)s[0] - RampX) < 1.46f).ToList();
            if (removed.Count != 2) { Mod.Log.Warn("Kalye Discovery: ramp bays not found, check layout."); return original; }
            foreach (var s in removed) s.Remove();
            plan["discoveryEntry"] = true;
            // Match the built-in parking connection rather than an ambulance garage, depot or cargo marker.
            _clubMarker = _markers.Where(m => m.TryGet<Game.Prefabs.SpawnLocation>(out var link) &&
                link.m_ConnectionType == Game.Prefabs.RouteConnectionType.Parking &&
                (link.m_RoadTypes & Game.Net.RoadTypes.Car) != 0 && !link.m_RequireAuthorization)
                .OrderByDescending(m => m.name.IndexOf("garage", StringComparison.OrdinalIgnoreCase) >= 0)
                .ThenBy(m => m.name, StringComparer.Ordinal).FirstOrDefault();
            if (_clubMarker == null || Net == null || !Find(Bay, out _))
            {
                Mod.Log.Warn("Kalye Discovery: no compatible parking marker, car path or bay prefab. Garage disabled, opening kept clear.");
                foreach (var m in _markers.Where(v => v.name.IndexOf("garage", StringComparison.OrdinalIgnoreCase) >= 0 || v.name.IndexOf("parking", StringComparison.OrdinalIgnoreCase) >= 0))
                    Mod.Log.Info($"Kalye garage candidate: {m.name}");
                return plan;
            }
            // One shared centreline. Node 2 is a T on the original aisle, not a coincident, disconnected endpoint.
            paths[1] = new JArray(-21.78f, 7.87f, RampX, 7.87f, 1, 2);
            paths.Add(new JArray(RampX, 7.87f, 21.75f, 7.87f, 2, 3));
            paths.Add(new JArray(RampX, 7.87f, RampX, -0.86f, 2, 4));
            plan["discoveryGarage"] = ClubCapacity;
            Mod.Log.Info($"Kalye Discovery: selected '{_clubMarker.name}', one two-way approach, requesting {ClubCapacity} virtual spaces plus {bays.Count} surface bays.");
            return plan;
        }

        private IEnumerable<ObjectSubObjectInfo> DiscoveryMarkers(JObject cars, int before)
        {
            if (cars["discoveryGarage"] != null && _clubMarker != null)
                yield return new ObjectSubObjectInfo { m_Object = _clubMarker, m_Position = new float3(-RampX, 0f, 1.54f),
                    m_Rotation = quaternion.RotateY(math.radians(180f)), m_ParentMesh = -1, m_GroupIndex = ++before, m_Probability = 100 };
            // The game makes a garage only between a car parking location and a place for people on foot in the same building:
            // without the second it has nowhere to put the drivers, and makes no garage lane at all.
            if (cars["discoveryGarage"] != null && _clubMarker != null)
            {
                var feet = _markers.Where(m => m != _clubMarker && m.TryGet<Game.Prefabs.SpawnLocation>(out var link) &&
                    link.m_ConnectionType == Game.Prefabs.RouteConnectionType.Pedestrian && link.m_RoadTypes == Game.Net.RoadTypes.None &&
                    link.m_TrackTypes == Game.Net.TrackTypes.None && !link.m_RequireAuthorization && !link.m_HangaroundOnLane)
                    .OrderByDescending(m => m.name.IndexOf("pedestrian", StringComparison.OrdinalIgnoreCase) >= 0)
                    .ThenBy(m => m.name.Length).ThenBy(m => m.name, StringComparer.Ordinal).ToList();
                Mod.Log.Info($"Kalye Discovery: for the drivers on foot {(feet.Count > 0 ? "'" + feet[0].name + "'" : "nothing")}, out of [{string.Join(", ", feet.Take(12).Select(m => m.name))}].");
                if (feet.Count > 0)
                    yield return new ObjectSubObjectInfo { m_Object = feet[0], m_Position = new float3(-RampX + 2.2f, 0f, 1.54f),
                        m_Rotation = quaternion.RotateY(math.radians(180f)), m_ParentMesh = -1, m_GroupIndex = ++before, m_Probability = 100 };
            }
            if (_prefabs.TryGetPrefab(new PrefabID(nameof(MarkerObjectPrefab), FootAccess), out var vip) && vip is ObjectPrefab rear)
                yield return new ObjectSubObjectInfo { m_Object = rear, m_Position = new float3(0f, 0f, 0.96f),
                    m_Rotation = quaternion.RotateY(math.radians(183f)), m_ParentMesh = -1, m_GroupIndex = ++before, m_Probability = 100 };
        }

        private NetPrefab _net;
        private NetPrefab Net => _net != null ? _net : _net = _prefabs.TryGetPrefab(new PrefabID(nameof(PathwayPrefab), CarPath), out var p) ? p as NetPrefab : null;

        public void WayIn(BuildingPrefab p, JObject cars, int depth)
        {
            if (Net == null) return;
            var nets = new List<ObjectSubNetInfo>();
            foreach (var w in cars["paths"])
            {
                float3 a = new float3(-(float)w[0], 0f, -(float)w[1]), d = new float3(-(float)w[2], 0f, -(float)w[3]);
                nets.Add(new ObjectSubNetInfo { m_NetPrefab = Net, m_BezierCurve = new Bezier4x3(a, math.lerp(a, d, 1f / 3f), math.lerp(a, d, 2f / 3f), d), m_NodeIndex = new int2((int)w[4], (int)w[5]), m_ParentMesh = new int2(-1, -1) });
            }
            var sub = p.AddComponent<ObjectSubNets>(); sub.m_InvertWhen = NetInvertMode.Never; sub.m_SubNets = nets.ToArray();
            var grounds = new List<ObjectSubAreaInfo>(); float side = p.m_LotWidth * 4f, back = -depth * 4f;
            if ((string)cars["way"] == "front")   // a lane and a row of cars between the street and the shop: the game's concrete under them, and all of it to walk on. y in the data runs to the back.
            {
                float near = -(float)cars["ground"][0], far = -(float)cars["ground"][1]; var corners = new[] { new float3(side - 0.3f, 0f, near), new float3(side - 0.3f, 0f, far), new float3(-side + 0.3f, 0f, far), new float3(-side + 0.3f, 0f, near) };
                if (_prefabs.TryGetPrefab(new PrefabID(nameof(SurfacePrefab), GravelModel), out var hard) && hard is AreaPrefab concrete) grounds.Add(Area(concrete, corners));
                if (_prefabs.TryGetPrefab(new PrefabID(nameof(SpacePrefab), OnFoot), out var feet) && feet is AreaPrefab steps) grounds.Add(Area(steps, corners));
                if (grounds.Count > 0) p.AddComponent<ObjectSubAreas>().m_SubAreas = grounds.ToArray();
                return;
            }
            if (Gravel != null) grounds.Add(Area(Gravel, new float3(side, 0f, 0.3f), new float3(side, 0f, back), new float3(-side, 0f, back), new float3(-side, 0f, 0.3f)));
            if (grounds.Count > 0) p.AddComponent<ObjectSubAreas>().m_SubAreas = grounds.ToArray();
            if (!_prefabs.TryGetPrefab(new PrefabID(nameof(SpacePrefab), OnFoot), out var walk) || !(walk is AreaPrefab area)) return;
            // On foot: along the driveway and all over the yard.
            float x = -(float)cars["x"], W = p.m_LotWidth * 4f - 0.3f, F = depth * 4f, l = math.max(-W, x - 1.7f), r = math.min(W, x + 1.7f);
            var nodes = new[] { new float3(l, 0f, F), new float3(r, 0f, F), new float3(r, 0f, 0f), new float3(W, 0f, 0f), new float3(W, 0f, -F + 0.4f), new float3(-W, 0f, -F + 0.4f), new float3(-W, 0f, 0f), new float3(l, 0f, 0f) }.ToList();
            if (cars["discoveryEntry"] != null)
            {
                // Extend the yard's walkable edge to the private door and the garage throat only.
                nodes.InsertRange(7, new[] { new float3(2.3f, 0f, 0f), new float3(2.3f, 0f, 1.19f),
                    new float3(-2.3f, 0f, 1.19f), new float3(-2.3f, 0f, 0f),
                    new float3(-12.64f, 0f, 0f), new float3(-12.64f, 0f, 1.83f),
                    new float3(-16.36f, 0f, 1.83f), new float3(-16.36f, 0f, 0f) }.Reverse());
            }
            for (int i = nodes.Count - 1; i > 0; i--) if (math.distance(nodes[i], nodes[i - 1]) < 0.2f) nodes.RemoveAt(i);
            grounds.Add(Area(area, nodes.ToArray())); (p.TryGet<ObjectSubAreas>(out var sub2) ? sub2 : p.AddComponent<ObjectSubAreas>()).m_SubAreas = grounds.ToArray();
        }

        private static ObjectSubAreaInfo Area(AreaPrefab area, params float3[] nodes) => new ObjectSubAreaInfo { m_AreaPrefab = area, m_NodePositions = nodes, m_ParentMeshes = nodes.Select(_ => -1).ToArray() };

        /// <summary>The game has no gravel to lay on the ground. This is its own concrete surface with other pictures on it.</summary>
        private const string GravelName = "Kalye Gravel", GravelModel = "Concrete Surface 01", GravelInstead = "Sand Surface 02";
        private AreaPrefab _gravel; private bool _gravelTried;
        private AreaPrefab Gravel
        {
            get
            {
                if (_gravelTried) return _gravel;
                _gravelTried = true;
                if (_prefabs.TryGetPrefab(new PrefabID(nameof(SurfacePrefab), GravelName), out var there) && there is AreaPrefab made) return _gravel = made;
                try
                {
                    if (!_prefabs.TryGetPrefab(new PrefabID(nameof(SurfacePrefab), GravelModel), out var m) || !m.TryGet<RenderedArea>(out var from) || from.m_Material == null) throw new Exception("no " + GravelModel + " to go by");
                    var g = (SurfacePrefab)m.Clone(GravelName); g.Remove<UIObject>(); g.Remove<ServiceObject>(); g.Remove<Unlockable>(); g.Remove<SpawnableArea>();   // not for the toolbar, never locked
                    var look = new Material(from.m_Material) { name = GravelName }; look.SetTexture("_BaseColorMap", Picture("gravel_colour.jpg", false)); look.SetTexture("_NormalMap", Picture("gravel_normal.jpg", true));
                    look.SetColor("_BaseColor", Color.white); look.SetFloat("colossal_UVScale", 0.25f);   // one picture for every 4 m
                    var r = g.GetComponent<RenderedArea>(); r.m_Version = RenderedArea.Version.Original; r.m_Material = look;
                    _prefabs.AddPrefab(g); _gravel = g;
                }
                catch (Exception e)
                {
                    Mod.Log.Warn(e, "Kalye: no gravel for the parking lots, sand instead.");
                    if (_prefabs.TryGetPrefab(new PrefabID(nameof(SurfacePrefab), GravelInstead), out var sand)) _gravel = sand as AreaPrefab;
                }
                return _gravel;
            }
        }

        private static Texture2D Picture(string name, bool normals)
        {
            using (var s = typeof(Fittings).Assembly.GetManifestResourceStream(name)) using (var b = new System.IO.MemoryStream())
            {
                s.CopyTo(b); var t = new Texture2D(2, 2, TextureFormat.RGBA32, true, normals) { name = "Kalye " + name, wrapMode = TextureWrapMode.Repeat, anisoLevel = 8 };
                t.LoadImage(b.ToArray(), false); t.Compress(true); t.Apply(true, true); return t;
            }
        }

        // ── Decal packs ──
        // Used when the player has them, never needed and never included: RealVision Decals by Miguel Rita, Cracks and Damage.
        // They are made to lie on the ground and shine down; here they are stood up against a wall.
        // The importer puts words of its own around a decal's name ("ExtraAssetsImporter Ground Graff - 01 Decal"): only the name counts.
        private static readonly Dictionary<string, string[]> Worn = new Dictionary<string, string[]>
        {
            ["decal_tag"] = new[] { "Graff - 01", "Graff - 02", "Graff - 03", "Graff - 04", "Graff - 05", "Graff - 06" },
            ["decal_crack"] = new[] { "Texture37 - Road Crack", "Texture38 - Road Crack", "Texture96 - Road Damage", "Texture97 - Road Damage", "Texture139 - Road Damage", "Crack - Medium 1", "Crack - Medium 2", "Crack - Medium 3", "Crack - Small 1", "Crack - Small 3", "Crack - Small 5" },
            ["decal_damp"] = new[] { "Texture147 - Muddy Stain", "Texture96 - Road Damage", "Texture97 - Road Damage" },
            ["decal_vine"] = new[] { "Texture169 - Wall Plant", "Texture170 - Wall Plant", "Texture171 - Wall Plant", "Texture172 - Wall Plant", "Texture173 - Wall Plant", "Texture174 - Wall Plant" },
        };
        private readonly List<StaticObjectPrefab> _decals = new List<StaticObjectPrefab>();
        private readonly Dictionary<string, List<(StaticObjectPrefab part, float3 size)>> _worn = new Dictionary<string, List<(StaticObjectPrefab, float3)>>(StringComparer.Ordinal);

        public bool HasDecals => Worn.Keys.Any(k => Installed(k).Count > 0);
        public string Decals => string.Join("; ", Worn.Keys.Select(k => $"{k.Substring(6)} {Installed(k).Count} of {Worn[k].Length} [{string.Join(" ", Installed(k).Select(d => $"{d.size.x:0.#}x{d.size.z:0.#}x{d.size.y:0.#}"))}]"));

        private static bool Named(string full, string name)
        {
            int at = full.IndexOf(name, StringComparison.Ordinal);
            return at > 0 && !char.IsLetterOrDigit(full[at - 1]) && at + name.Length < full.Length && !char.IsLetterOrDigit(full[at + name.Length]);
        }

        /// <summary>Those the player has, that stick to buildings.</summary>
        private List<(StaticObjectPrefab part, float3 size)> Installed(string kind)
        {
            if (_worn.TryGetValue(kind, out var list)) return list;
            list = new List<(StaticObjectPrefab, float3)>();
            foreach (string name in Worn[kind])
            {
                var part = _decals.Find(p => Named(p.name, name));
                if (part?.m_Meshes == null || part.m_Meshes.Length == 0 || !(part.m_Meshes[0].m_Mesh is RenderPrefab mesh)) continue;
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
            var at = Place(m); at.y = math.max(at.y, 0.1f + 0.5f * (upright ? pick.size.x : pick.size.z));   // never into the ground: it would smear over the grass
            // Its picture lies in x and z and shines down along y: y goes out of the wall, z up the wall.
            return new ObjectSubObjectInfo { m_Object = pick.part, m_Position = at, m_Rotation = quaternion.LookRotation(upright ? math.cross(out_, up) : up, out_), m_ParentMesh = 0, m_Probability = 100 };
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

        /// <summary>How a part of a marquee goes on and off: seconds for one round, and brightness over that round. "run3of13": the fourth of thirteen letters that a light runs through
        /// without end: each flares up as it passes and fades to a glow, so that the line can always be read. "bulb0", "bulb1": bulbs that take turns.
        /// Parts with rounds of equal length keep time with each other on one building.</summary>
        public static (float seconds, UnityEngine.AnimationCurve curve) Turn(string kind)
        {
            float seconds; Func<float, float> at; var times = new List<float> { 0f, 1f };
            if (kind.StartsWith("run", StringComparison.Ordinal))
            {
                var k = kind.Substring(3).Split(new[] { "of" }, StringSplitOptions.None); float c = (int.Parse(k[0]) + 0.5f) / int.Parse(k[1]); const float rise = 0.02f, tail = 0.42f, glow = 0.24f; seconds = 3.6f;
                at = t => { float d = (t - c + 2f) % 1f; return glow + (1f - glow) * (d > 1f - rise ? (d - 1f + rise) / rise : math.max(0f, 1f - d / tail)); };
                foreach (float d in new[] { -rise, 0f, tail }) times.Add((c + d + 1f) % 1f);
            }
            else { bool second = kind.EndsWith("1", StringComparison.Ordinal); seconds = 0.9f; at = t => (t % 1f < 0.5f) != second ? 1f : 0f; times.AddRange(new[] { 0.49f, 0.5f, 0.99f }); }
            var keys = times.Distinct().OrderBy(t => t).Select(t => new Keyframe(t, at(t == 1f ? 0f : t))).ToArray();
            for (int i = 0; i < keys.Length; i++)   // straight lines between them
            {
                if (i > 0) keys[i].inTangent = (keys[i].value - keys[i - 1].value) / (keys[i].time - keys[i - 1].time);
                if (i < keys.Length - 1) keys[i].outTangent = (keys[i + 1].value - keys[i].value) / (keys[i + 1].time - keys[i].time);
            }
            return (seconds, new UnityEngine.AnimationCurve(keys));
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
