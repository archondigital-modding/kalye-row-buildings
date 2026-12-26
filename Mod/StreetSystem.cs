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
        private const int Levels = 5, ScanEvery = 120;
        private const float Crime = 40f, Noise = 12f, Glow = 0.05f;

        private static readonly ResourceInEditor[] ShopGoods =
        {
            ResourceInEditor.ConvenienceFood, ResourceInEditor.Food, ResourceInEditor.Meals, ResourceInEditor.Pharmaceuticals,
            ResourceInEditor.Beverages, ResourceInEditor.Textiles, ResourceInEditor.Entertainment, ResourceInEditor.Recreation,
        };
        private static readonly ResourceInEditor[] ClubGoods = { ResourceInEditor.Entertainment, ResourceInEditor.Beverages };
        /// <summary>Raw materials that no shop buys: leaving some out marks a building without changing who can move in.</summary>
        private static readonly ResourceInEditor[] Marks = { ResourceInEditor.Ore, ResourceInEditor.Coal, ResourceInEditor.Stone, ResourceInEditor.Oil, ResourceInEditor.Cotton };

        private PrefabSystem _prefabs;
        private EntityQuery _all;
        private int _tick, _seen = -1;
        private bool _failed;
        private ZonePrefab _zone;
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
            Scan();
        }

        /// <summary>What the game made of it, for the log.</summary>
        protected override void OnGameLoadingComplete(Purpose purpose, GameMode mode)
        {
            base.OnGameLoadingComplete(purpose, mode);
            if (_zone == null || !_prefabs.TryGetEntity(_zone, out var zone)) return;
            var z = EntityManager.GetComponentData<ZoneData>(zone);
            int ready = 0, homes = 0;
            foreach (string mesh in _made)
                if (_prefabs.TryGetPrefab(new PrefabID(nameof(BuildingPrefab), NameOf(mesh, 1)), out var p) && _prefabs.TryGetEntity(p, out var e)
                    && EntityManager.HasComponent<SpawnableBuildingData>(e) && EntityManager.GetComponentData<SpawnableBuildingData>(e).m_ZonePrefab == zone)
                { ready++; homes += EntityManager.GetComponentData<BuildingPropertyData>(e).m_ResidentialProperties; }
            Mod.Log.Info($"Kalye: {mode}, zone number {z.m_ZoneType.m_Index}, flags {z.m_ZoneFlags}, locked {EntityManager.HasEnabledComponent<Locked>(zone)}; {ready} buildings can grow, {homes} homes in all of them.");
        }

        [Preserve]
        protected override void OnUpdate()
        {
            if (_tick++ % ScanEvery == 0) Scan();
        }

        private void Scan()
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
                MakeBuildings(all);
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
            p.AddOrGetComponent<UIObject>().m_Priority += 1;
            if (!_prefabs.AddPrefab(p)) throw new InvalidOperationException("the game refused the zone");
            Mod.Log.Info($"Kalye: zone made from '{model.name}', group '{p.GetComponent<UIObject>().m_Group.name}'.");
            return p;
        }

        private void MakeBuildings(List<PrefabBase> all)
        {
            var meshes = new Dictionary<string, RenderPrefab>(StringComparer.Ordinal);
            foreach (var r in all.OfType<RenderPrefab>())
            {
                if (!r.name.StartsWith("KLY", StringComparison.Ordinal) || r.isBuiltin) continue;
                Dim(r);   // the meshes for far away too
                if (r.name.IndexOf("_LOD", StringComparison.Ordinal) < 0) meshes[r.name.Split(' ')[0]] = r;
            }
            var list = JArray.Parse(Read("buildings.json"));
            int before = _made.Count; int index = -1; var missing = new List<string>();
            var fittings = new Fittings(_prefabs, all);
            foreach (JObject b in list)
            {
                index++;
                string mesh = (string)b["mesh"];
                if (_made.Contains(mesh)) continue;
                if (!meshes.TryGetValue(mesh, out var render)) { missing.Add(mesh); continue; }
                var props = fittings.Props((JArray)b["mounts"], (int)b["floors"], mesh[mesh.LastIndexOf('_') + 1] - '0'); var lights = fittings.Lights((JArray)b["mounts"]);
                for (int level = 1; level <= Levels; level++)
                {
                    string name = NameOf(mesh, level);
                    if (_prefabs.TryGetPrefab(new PrefabID(nameof(BuildingPrefab), name), out _)) continue;
                    var p = PrefabBase.Create<BuildingPrefab>(name);
                    int at = mesh.LastIndexOf('_');
                    p.m_LotWidth = mesh[at + 1] - '0'; p.m_LotDepth = mesh[at + 3] - '0';
                    p.m_Meshes = new[] { new ObjectMeshInfo { m_Mesh = render, m_Position = default, m_Rotation = quaternion.identity } };
                    var grows = p.AddComponent<SpawnableBuilding>(); grows.m_ZoneType = _zone; grows.m_Level = (byte)level; grows.m_LevelUpResources = new ResourceStackInEditor[0];
                    var holds = p.AddComponent<BuildingProperties>();
                    holds.m_ResidentialProperties = (int)b["homes"]; holds.m_AllowedSold = (bool)b["club"] ? ClubGoods : ShopGoods; holds.m_AllowedInput = Signature(index);
                    holds.m_AllowedManufactured = new ResourceInEditor[0]; holds.m_AllowedStored = new ResourceInEditor[0]; holds.m_SpaceMultiplier = 1f;
                    if (props.Length > 0) p.AddComponent<ObjectSubObjects>().m_SubObjects = props;
                    if (lights.Count > 0) p.AddComponent<EffectSource>().m_Effects = lights;
                    if (!_prefabs.AddPrefab(p)) throw new InvalidOperationException("the game refused " + name);
                }
                _made.Add(mesh);
                Mod.Log.Info($"Kalye: {mesh} ready, {props.Length} props, {lights.Count} lights, mesh from {render.bounds.min} to {render.bounds.max}.");
            }
            if (_made.Count == before) return;
            Name(list);
            Mod.Log.Info($"Kalye: {_made.Count} of {list.Count} buildings in the zone.{(missing.Count > 0 ? " Not imported: " + string.Join(", ", missing) : "")}");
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
            foreach (var l in e.m_SingleLights) l.intensity = Glow;
        }

        private static void Name(JArray list)
        {
            var t = new Dictionary<string, string> { [$"Assets.NAME[{ZoneName}]"] = "Kalye", [$"Assets.DESCRIPTION[{ZoneName}]"] = "Manila street frontage: shops, eateries and karaoke bars below, homes above. Lively at night, and rough. Zone it two or three cells deep." };
            foreach (JObject b in list)
                for (int level = 1; level <= Levels; level++)
                {
                    string id = NameOf((string)b["mesh"], level);
                    t[$"Assets.NAME[{id}]"] = (string)b["name"];
                    t[$"Assets.DESCRIPTION[{id}]"] = "A Kalye row building: a shop below and homes above.";
                }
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
