// Makes the "Kalye" zone and one building per imported KLY mesh and level.
//
// The zone is a copy of the game's own mixed housing zone, so it keeps working when the game changes; only its goods, crime,
// noise and colour are ours. A building looks the same at every level: levels are separate prefabs with the same mesh.
// The game levels a building into any other with the same lot, goods and allowed inputs. Every building therefore gets
// its own set of allowed inputs (see Signature), or a sari-sari store would turn into a karaoke bar.
// Saves refer to these prefabs by name: never rename them.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using Colossal.Entities;
using Colossal.Serialization.Entities;
using Game;
using Game.Economy;
using Game.Prefabs;
using Newtonsoft.Json.Linq;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine.Scripting;
using Color = UnityEngine.Color;

namespace Kalye
{
    public sealed partial class StreetSystem : GameSystemBase
    {
        public const string ZoneName = "Kalye", BuildingPrefix = "Kalye ";
        private const int Levels = 5, ScanEvery = 120, MostWaits = 90;
        private const float Crime = 40f, Noise = 12f, Glow = 0.05f;

        private static readonly ResourceInEditor[] ShopGoods =
        {
            ResourceInEditor.ConvenienceFood, ResourceInEditor.Food, ResourceInEditor.Meals, ResourceInEditor.Pharmaceuticals,
            ResourceInEditor.Beverages, ResourceInEditor.Textiles, ResourceInEditor.Entertainment, ResourceInEditor.Recreation,
        };
        private static readonly ResourceInEditor[] ClubGoods = { ResourceInEditor.Entertainment, ResourceInEditor.Beverages };
        /// <summary>Raw materials that no shop buys: leaving some out marks a building without changing who can move in.</summary>
        private static readonly ResourceInEditor[] Marks = { ResourceInEditor.Ore, ResourceInEditor.Coal, ResourceInEditor.Stone, ResourceInEditor.Oil, ResourceInEditor.Cotton, ResourceInEditor.Minerals };

        private PrefabSystem _prefabs;
        private EntityQuery _all;
        private int _tick, _seen = -1, _waits, _last, _calm;
        private bool _failed;
        private ZonePrefab _zone;
        /// <summary>Every building we made, by its entity; filled when a city has loaded.</summary>
        internal readonly Dictionary<Entity, NeighbourSystem.Kind> Kinds = new Dictionary<Entity, NeighbourSystem.Kind>();
        /// <summary>From a plain building to the same one with its billboard up.</summary>
        internal readonly Dictionary<Entity, Entity> Twins = new Dictionary<Entity, Entity>();
        private readonly HashSet<string> _made = new HashSet<string>(StringComparer.Ordinal);

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate();
            _prefabs = World.GetOrCreateSystemManaged<PrefabSystem>();
            _all = GetEntityQuery(ComponentType.ReadOnly<PrefabData>());
        }

        /// <summary>Before a city loads: its save may refer to our prefabs.</summary>
        protected override void OnGamePreload(Purpose purpose, GameMode mode)
        {
            base.OnGamePreload(purpose, mode);
            Scan(mode != GameMode.MainMenu);
        }

        /// <summary>What the game made of it, for the log.</summary>
        protected override void OnGameLoadingComplete(Purpose purpose, GameMode mode)
        {
            base.OnGameLoadingComplete(purpose, mode);
            if (_zone == null || !_prefabs.TryGetEntity(_zone, out var zone)) return;
            var z = EntityManager.GetComponentData<ZoneData>(zone);
            int ready = 0, homes = 0;
            Kinds.Clear(); Twins.Clear();
            foreach (JObject b in JArray.Parse(Read("buildings.json")))
                for (int level = 1; level <= Levels; level++)
                    if (_prefabs.TryGetPrefab(new PrefabID(nameof(BuildingPrefab), NameOf((string)b["id"], level)), out var k) && _prefabs.TryGetEntity(k, out var ke))
                    {
                        Kinds[ke] = new NeighbourSystem.Kind { Front = Front((string)b["mesh"]), Lot = $"{b["w"]}x{b["d"]}{b["corner"]}", Level = level, Club = (bool)b["club"], Part = (bool?)b["part"] == true, Ads = b["plain"] != null, Size = new float2((int)b["w"], (int)b["d"]) * 8f };
                        if (b["plain"] != null && _prefabs.TryGetPrefab(new PrefabID(nameof(BuildingPrefab), NameOf((string)b["plain"], level)), out var q) && _prefabs.TryGetEntity(q, out var qe)) Twins[qe] = ke;
                    }
            int retired = Retire();
            foreach (string mesh in _made)
                if (_prefabs.TryGetPrefab(new PrefabID(nameof(BuildingPrefab), NameOf(mesh, 1)), out var p) && _prefabs.TryGetEntity(p, out var e)
                    && EntityManager.HasComponent<SpawnableBuildingData>(e) && EntityManager.GetComponentData<SpawnableBuildingData>(e).m_ZonePrefab == zone)
                { ready++; homes += EntityManager.GetComponentData<BuildingPropertyData>(e).m_ResidentialProperties; }
            Mod.Log.Info($"Kalye: {mode}, zone number {z.m_ZoneType.m_Index}, flags {z.m_ZoneFlags}, locked {EntityManager.HasEnabledComponent<Locked>(zone)}; {ready} buildings can grow, {homes} homes in all of them.{(retired > 0 ? $" {retired} are no longer built." : "")}");
            if (mode == GameMode.Game && purpose == Purpose.LoadGame) Refit();
        }

        /// <summary>A save keeps the aircons and pots of the day a building went up. Ask the game to go over them again, or they hang where an older version of the mod had them.</summary>
        private void Refit()
        {
            int n = 0;
            using (var query = EntityManager.CreateEntityQuery(ComponentType.ReadOnly<Game.Buildings.Building>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.ReadOnly<Game.Objects.SubObject>(), ComponentType.Exclude<Game.Common.Deleted>(), ComponentType.Exclude<Game.Tools.Temp>()))
            using (var buildings = query.ToEntityArray(Allocator.Temp))
                foreach (var b in buildings)
                {
                    if (!Kinds.ContainsKey(EntityManager.GetComponentData<PrefabRef>(b).m_Prefab)) continue;
                    EntityManager.AddComponentData(EntityManager.CreateEntity(ComponentType.ReadOnly<Game.Common.Event>()), new Game.Objects.SubObjectsUpdated(b)); n++;
                }
            Mod.Log.Info($"Kalye: asked the game to go over the fittings of {n} buildings.");
        }

        /// <summary>Driveways without parking and the hotel without its yard: the game may know them, but not choose them. NeighbourSystem rebuilds the ones that stand.</summary>
        private int Retire()
        {
            int n = 0;
            foreach (var k in Kinds)
                if ((k.Value.Part || k.Value.Ads) && EntityManager.HasComponent<BuildingSpawnGroupData>(k.Key)) { EntityManager.SetSharedComponent(k.Key, new BuildingSpawnGroupData(Game.Zones.ZoneType.None)); if (k.Value.Part) n++; }
            return n;
        }

        [Preserve]
        protected override void OnUpdate()
        {
            if (_tick++ % ScanEvery == 0) Scan();
        }

        /// <param name="now">A city is about to load: make the buildings even if some of the game's parts are missing.</param>
        private void Scan(bool now = false)
        {
            if (_failed) return;
            int count = _all.CalculateEntityCount();
            if (count == _seen) return;
            try
            {
                var all = new List<PrefabBase>(count);
                using (var entities = _all.ToEntityArray(Allocator.Temp))
                    foreach (var e in entities) if (_prefabs.TryGetPrefab<PrefabBase>(e, out var p) && p != null && !string.IsNullOrEmpty(p.name)) all.Add(p);
                if (_zone == null) _zone = MakeZone(all);
                if (_zone == null) return;   // the game's own prefabs are not loaded yet
                if (!MakeBuildings(all, now)) return;
                _seen = _all.CalculateEntityCount();
            }
            catch (Exception e)
            {
                _failed = true;
                Mod.Log.Error(e, "Kalye: making the zone and its buildings failed");
            }
        }

        private ZonePrefab MakeZone(List<PrefabBase> all)
        {
            if (_prefabs.TryGetPrefab(new PrefabID(nameof(ZonePrefab), ZoneName), out var old) && old is ZonePrefab had) return had;
            ZonePrefab model = null;
            foreach (var z in all.OfType<ZonePrefab>())
                if (z.isBuiltin && z.m_AreaType == Game.Zones.AreaType.Residential && z.TryGet<ZoneProperties>(out var zp) && zp.m_ResidentialProperties > 0f && zp.m_AllowedSold != null && zp.m_AllowedSold.Length > 0
                    && z.TryGet<UIObject>(out var ui) && ui.m_Group != null && (model == null || string.CompareOrdinal(z.name, model.name) < 0)) model = z;
            if (model == null) return null;

            var p = (ZonePrefab)model.Clone(ZoneName);
            p.Remove<ThemeObject>();          // for every theme
            p.Remove<Unlockable>();
            p.Remove<ObsoleteIdentifiers>();
            p.Remove<AssetPackItem>();
            p.m_Color = new Color(0.93f, 0.33f, 0.45f, model.m_Color.a);
            p.m_Edge = new Color(1f, 0.72f, 0.25f, model.m_Edge.a);
            var goods = p.AddOrGetComponent<ZoneProperties>(); goods.m_AllowedSold = ShopGoods;
            p.AddOrGetComponent<CrimeAccumulation>().m_CrimeRate = Crime;
            p.AddOrGetComponent<ZonePollution>().m_NoisePollution = Noise;
            var button = p.AddOrGetComponent<UIObject>(); button.m_Priority += 1;
            if (Mod.Icon != null) button.m_Icon = Mod.Icon;
            if (!_prefabs.AddPrefab(p)) throw new InvalidOperationException("the game refused the zone");
            Mod.Log.Info($"Kalye: zone made from '{model.name}', group '{p.GetComponent<UIObject>().m_Group.name}'.");
            return p;
        }

        private bool MakeBuildings(List<PrefabBase> all, bool now)
        {
            var meshes = new Dictionary<string, RenderPrefab>(StringComparer.Ordinal);
            foreach (var r in all.OfType<RenderPrefab>())
            {
                if (!r.name.StartsWith("KLY", StringComparison.Ordinal) || r.isBuiltin) continue;
                Dim(r);   // the meshes for far away too
                if (r.name.IndexOf("_LOD", StringComparison.Ordinal) < 0) meshes[r.name.Split(' ')[0]] = r;
            }
            MakeDecals(meshes);
            var list = JArray.Parse(Read("buildings.json"));
            int before = _made.Count; int index = -1; var missing = new List<string>();
            var fittings = new Fittings(_prefabs, all);
            // Antennas and dishes turn up a little later than the rest while the game starts.
            // Decal packs come last: wait until they are in and nothing more is coming. A city that loads first simply goes without.
            _calm = all.Count == _last ? _calm + 1 : 0; _last = all.Count; bool settled = !Decals || fittings.HasDecals && _calm >= 5;   // they come in bursts
            if (!now && !(fittings.Complete && settled) && _waits++ < MostWaits) return false;
            var yards = JObject.Parse(Read("yards.json")); var marks = new Dictionary<string, int>(StringComparer.Ordinal);
            var backs = new Dictionary<string, JArray>(StringComparer.Ordinal);
            foreach (JObject b in list) { if (b["mounts"] != null) backs[(string)b["mesh"]] = (JArray)b["mounts"]; if (b["admounts"] != null) backs[(string)b["mesh"] + "_ad"] = (JArray)b["admounts"]; }
            var same = new Dictionary<string, (int mark, int index)>(StringComparer.Ordinal);
            foreach (JObject b in list)
            {
                index++;
                // A "part" is only a front half: it grows with its own back or not at all. It is still made, because cities from before 0.4.2 have some; see Retire.
                string mesh = (string)b["mesh"], id = (string)b["id"], yard = (string)b["yard"];
                int width = (int)b["w"], depth = (int)b["d"], own = mesh[mesh.LastIndexOf('_') + 3] - '0', rear = depth - own;
                string lot = width + "x" + depth; int mark, seed = index;   // only buildings on equal lots can turn into one another
                bool ads = b["plain"] != null, unique = (bool?)b["unique"] == true; if (ads) (mark, seed) = same[(string)b["plain"]]; else { marks.TryGetValue(lot, out mark); marks[lot] = mark + 1; same[id] = (mark, index); }   // one with a billboard levels up as the plain one does
                if (_made.Contains(id)) continue;
                if (!meshes.TryGetValue(mesh, out var render)) { missing.Add(mesh); continue; }
                RenderPrefab behind = null; if (yard != null && !meshes.TryGetValue(yard, out behind)) { missing.Add(yard); continue; }
                // The street is at +z: the building moves forward on its deeper lot, the yard fills the rest.
                float aside = (float?)b["dx"] ?? 0f;
                var mounts = Shift(backs[ads ? mesh + "_ad" : mesh], -4f * rear, aside); if (behind != null) mounts.Merge(Shift((JArray)yards[yard]["mounts"], 4f * own));
                string slab = (string)b["slab"]; RenderPrefab way = null; float beside = (float?)b["slabx"] ?? 0f;
                if (slab != null) { if (!meshes.TryGetValue(slab, out way)) { missing.Add(slab); continue; } mounts.Merge(Shift((JArray)yards[slab]["mounts"], -4f * rear, beside)); }
                var props = fittings.Props(mounts, (int)b["floors"], width, seed); var lights = fittings.Lights(mounts);
                var shapes = new List<ObjectMeshInfo> { new ObjectMeshInfo { m_Mesh = render, m_Position = new float3(-aside, 0f, 4f * rear), m_Rotation = quaternion.identity } };
                if (behind != null) shapes.Add(new ObjectMeshInfo { m_Mesh = behind, m_Position = new float3(0f, 0f, -4f * own), m_Rotation = quaternion.identity });
                if (way != null) shapes.Add(new ObjectMeshInfo { m_Mesh = way, m_Position = new float3(-beside, 0f, 4f * rear), m_Rotation = quaternion.identity });
                bool whole = true;   // what shines on it, if that has meshes of its own
                foreach (JArray sign in b["signs"] ?? new JArray())
                    if (meshes.TryGetValue((string)sign[0], out var shine)) shapes.Add(new ObjectMeshInfo { m_Mesh = Shine(shine, (string)sign[1]), m_Position = new float3(-aside, 0f, 4f * rear), m_Rotation = quaternion.identity }); else { missing.Add((string)sign[0]); whole = false; }
                if (!whole) continue;
                var cars = (JObject)b["parking"];
                if (id == "KLYDisko03_6x4") cars = fittings.DiscoveryParking(cars);
                if (cars != null) props = props.Concat(fittings.Bays(cars, props.Length)).ToArray();
                for (int level = 1; level <= (unique ? 1 : Levels); level++)
                {
                    string name = NameOf(id, level);
                    if (_prefabs.TryGetPrefab(new PrefabID(nameof(BuildingPrefab), name), out _)) continue;
                    var p = PrefabBase.Create<BuildingPrefab>(name);
                    p.m_LotWidth = width; p.m_LotDepth = depth;
                    // The game knows corners: these are its first choice where two streets meet, and rare anywhere else.
                    string corner = (string)b["corner"]; if (corner != "") p.m_AccessType = corner == "right" ? BuildingAccessType.RightCorner : BuildingAccessType.LeftCorner;
                    p.m_Meshes = shapes.ToArray();
                    if (unique) Unique(p, all, (string)b["name"], (string)b["icon"]);
                    else
                    {
                        var grows = p.AddComponent<SpawnableBuilding>(); grows.m_ZoneType = _zone; grows.m_Level = (byte)level; grows.m_LevelUpResources = new ResourceStackInEditor[0];
                    }
                    var holds = p.AddComponent<BuildingProperties>();
                    holds.m_ResidentialProperties = (int)b["homes"]; holds.m_AllowedSold = (bool)b["club"] ? ClubGoods : ShopGoods; holds.m_AllowedInput = Signature(mark);
                    holds.m_AllowedManufactured = new ResourceInEditor[0]; holds.m_AllowedStored = new ResourceInEditor[0]; holds.m_SpaceMultiplier = 1f;
                    if (props.Length > 0) p.AddComponent<ObjectSubObjects>().m_SubObjects = props;
                    if (id == "KLYDisko03_6x4" && cars != null && cars["discoveryGarage"] != null)
                    {
                        var garage = p.AddComponent<Game.Prefabs.ParkingFacility>();
                        garage.m_GarageMarkerCapacity = (int)cars["discoveryGarage"];
                        garage.m_ComfortFactor = 0.85f;
                    }
                    if (cars != null) fittings.WayIn(p, cars, depth);
                    if (lights.Count > 0) p.AddComponent<EffectSource>().m_Effects = lights;
                    if (!_prefabs.AddPrefab(p)) throw new InvalidOperationException("the game refused " + name);
                }
                _made.Add(id);
                Mod.Log.Info($"Kalye: {id} ready, {props.Length} props, {lights.Count} lights{(yard == null ? "" : ", behind it " + yard)}.");
            }
            if (_made.Count == before) return true;
            Name(list);
            Mod.Log.Info($"Kalye: decals from other packs: {fittings.Decals}.");
            Mod.Log.Info($"Kalye: {_made.Count} of {list.Count} buildings in the zone.{(missing.Count > 0 ? " Not imported: " + string.Join(", ", missing.Distinct()) : "")}");
            return true;
        }

        /// <summary>The importer that decal packs use is there.</summary>
        private static bool Decals => AppDomain.CurrentDomain.GetAssemblies().Any(a => a.GetName().Name == "ExtraAssetsImporter");

        /// <summary>The same places on a deeper lot; y runs to the back.</summary>
        private static JArray Shift(JArray mounts, float y, float x = 0f)
        {
            var copy = (JArray)mounts.DeepClone();
            foreach (var m in copy) { m[2] = (float)m[2] + y; m[1] = (float)m[1] + x; }
            return copy;
        }

        /// <summary>Two versions of one warehouse with another board are still twins to the eye, and so are the two ends of a corner building.</summary>
        private static string Front(string mesh)
        {
            string n = mesh.Substring(0, mesh.IndexOf('_'));
            return n.StartsWith("KLYHardware", StringComparison.Ordinal) || n.StartsWith("KLYBodega", StringComparison.Ordinal) ? n.TrimEnd('0', '1', '2', '3', '4', '5', '6', '7') : n.TrimEnd('L', 'R');
        }

        private static string NameOf(string mesh, int level) => $"{BuildingPrefix}{mesh.Substring(3)} L{level}";

        /// <summary>All goods except a few raw ones; which ones differs for every building.</summary>
        internal static ResourceInEditor[] Signature(int index)
        {
            var list = new List<ResourceInEditor>();
            for (int r = 1; r < (int)ResourceInEditor.Count; r++)
            {
                int mark = Array.IndexOf(Marks, (ResourceInEditor)r);
                if (mark < 0 || (index + 1 & 1 << mark) == 0) list.Add((ResourceInEditor)r);
            }
            return list.ToArray();
        }

        /// <summary>The importer turns the glow all the way up.</summary>
        private static void Dim(RenderPrefab mesh)
        {
            if (!mesh.TryGet<EmissiveProperties>(out var e) || !e.hasSingleLights) return;
            // The separate navy-and-white Fernando's lightbox has a much larger lit area than a neon tube.
            // Apply to the imported sign and its two LODs, never to the supermarket mesh or the other clubs.
            const string fernandos = "KLYMart02N_6x6";
            const float backingGlow = 0.01f;
            string id = mesh.name.Split(' ')[0];
            bool backing = id == fernandos || id == fernandos + "_LOD1" || id == fernandos + "_LOD2";
            foreach (var l in e.m_SingleLights) l.intensity = backing ? backingGlow : Glow;
        }

        /// <summary>One to a city, placed by hand, from the first day on: a signature building of our zone. It stands in the menu where the game's own ones for homes and shops do.</summary>
        private void Unique(BuildingPrefab p, List<PrefabBase> all, string called, string icon)
        {
            p.AddComponent<PlaceableZonedBuilding>().m_ZoneType = _zone; p.AddComponent<UniqueObject>(); p.AddComponent<SignatureBuilding>().m_XPReward = 300;
            UIObject best = null; int mark = -1;
            foreach (var q in all.OfType<BuildingPrefab>())
            {
                if (!q.isBuiltin || !q.Has<SignatureBuilding>() || !q.TryGet<UIObject>(out var ui) || ui.m_Group == null || !q.TryGet<PlaceableZonedBuilding>(out var of) || of.m_ZoneType == null) continue;
                bool shops = of.m_ZoneType.TryGet<ZoneProperties>(out var zp) && zp.m_AllowedSold != null && zp.m_AllowedSold.Length > 0;
                int m = (of.m_ZoneType.m_AreaType == Game.Zones.AreaType.Residential ? 2 : of.m_ZoneType.m_AreaType == Game.Zones.AreaType.Commercial ? 1 : 0) + (shops ? 2 : 0);
                if (m > mark) (best, mark) = (ui, m);
            }
            if (best == null) { Mod.Log.Warn($"Kalye: no menu for unique buildings found; {called} is only in Find It."); return; }
            var button = p.AddComponent<UIObject>(); button.m_Group = best.m_Group; button.m_Priority = best.m_Priority + 1; button.m_Icon = Mod.Picture(icon) ?? best.m_Icon;
            Mod.Log.Info($"Kalye: {called} is in the menu under '{best.m_Group.name}'.");
        }

        /// <summary>A part of a marquee that goes on and off, see <see cref="Fittings.Turn"/>. The game reads the timing when a mesh is added, so this needs copies of the imported ones, those for far away as well.</summary>
        private RenderPrefab Shine(RenderPrefab mesh, string turn)
        {
            if (turn == null) return mesh;
            var (seconds, curve) = Fittings.Turn(turn);
            RenderPrefab Copy(RenderPrefab from)
            {
                string name = "Kalye Turns " + from.name.Split(' ')[0];
                if (_prefabs.TryGetPrefab(new PrefabID(nameof(RenderPrefab), name), out var had) && had is RenderPrefab done) return done;
                if (!from.TryGet<EmissiveProperties>(out var glow) || !glow.hasSingleLights) { Mod.Log.Warn($"Kalye: {from.name} does not glow, so it stays as it is."); return from; }
                var copy = (RenderPrefab)from.Clone(name); copy.Remove<ObsoleteIdentifiers>();
                var e = copy.GetComponent<EmissiveProperties>();
                e.m_AnimationCurves = new List<EmissiveProperties.AnimationProperties> { new EmissiveProperties.AnimationProperties { m_Duration = seconds, m_Curve = curve } };
                e.m_SingleLights = glow.m_SingleLights.Select(l => new EmissiveProperties.SingleLightMapping { materialId = l.materialId, purpose = EmissiveProperties.Purpose.NeonSign, color = l.color, colorOff = Color.black, intensity = Glow, luminance = l.luminance, responseTime = 0.04f, animationIndex = 0 }).ToList();
                if (copy.TryGet<LodProperties>(out var far) && far.m_LodMeshes != null) far.m_LodMeshes = far.m_LodMeshes.Select(m => m == null ? m : Copy(m)).ToArray();
                if (!_prefabs.AddPrefab(copy)) throw new InvalidOperationException("the game refused " + name);
                return copy;
            }
            try { return Copy(mesh); } catch (Exception e) { Mod.Log.Warn(e, $"Kalye: {mesh.name} cannot go on and off, it stays lit."); return mesh; }
        }

        /// <summary>The graffiti once more, as decals to put anywhere by hand (Find It lists them).</summary>
        private void MakeDecals(Dictionary<string, RenderPrefab> meshes)
        {
            int made = 0;
            foreach (JObject d in JArray.Parse(Read("decals.json")))
            {
                string id = "Kalye " + (string)d["mesh"];
                if (!meshes.TryGetValue((string)d["mesh"], out var shape) || _prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), id), out _)) continue;
                if (!shape.Has<DecalProperties>()) { Mod.Log.Warn($"Kalye: {d["mesh"]} was not imported as a decal."); continue; }
                var p = PrefabBase.Create<StaticObjectPrefab>(id);
                p.m_Meshes = new[] { new ObjectMeshInfo { m_Mesh = shape, m_Position = float3.zero, m_Rotation = quaternion.identity } };
                p.AddComponent<PlaceableObject>().m_ConstructionCost = 0u;
                if (_prefabs.AddPrefab(p)) made++;
            }
            if (made > 0) Mod.Log.Info($"Kalye: {made} graffiti decals.");
        }

        private static void Name(JArray list)
        {
            var t = new Dictionary<string, string> { [$"Assets.NAME[{ZoneName}]"] = "Kalye", [$"Assets.DESCRIPTION[{ZoneName}]"] = "Manila street frontage: shops, eateries and karaoke bars below, homes above. Lively at night, and rough. Zone it two to six cells deep: the deeper, the more goes on in the back." };
            foreach (JObject b in list)
                for (int level = 1; level <= Levels; level++)
                {
                    string id = NameOf((string)b["id"], level);
                    string side = (string)b["corner"];
                    // Told apart in lists such as Find It; every level looks the same.
                    t[$"Assets.NAME[{id}]"] = (string)b["name"] + (side == "" ? "" : $", {side} corner") + (b["back"] == null ? "" : ", " + (string)b["back"]) + (b["plain"] == null ? "" : ", with billboard") + (level == 1 ? "" : $" (level {level})");
                    t[$"Assets.DESCRIPTION[{id}]"] = (bool?)b["unique"] == true ? (string)b["about"] : (string)b["corner"] == "" ? "A Kalye row building: a shop below and homes above" + (b["back"] == null ? "." : $", {b["back"]}.") : $"A Kalye street corner with shops on two streets, for the {b["corner"]} end of a block as seen from the street.";
                }
            foreach (JObject d in JArray.Parse(Read("decals.json"))) { t[$"Assets.NAME[Kalye {d["mesh"]}]"] = (string)d["name"]; t[$"Assets.DESCRIPTION[Kalye {d["mesh"]}]"] = "Sprayed on, no background. For walls, roads and the ground."; }
            Texts.Add(t);
        }

        private static string Read(string name)
        {
            using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream(name))
            using (var r = new StreamReader(s ?? throw new FileNotFoundException(name)))
                return r.ReadToEnd();
        }
    }
}
