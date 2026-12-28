// Billboards where there is somebody to see them. Some buildings have a twin with a billboard on the roof. The zone only ever builds the plain one;
// this puts the twin in its place at some of the crossings, along wide roads, in sight of highways, and on some buildings of the highest level. The people inside stay.
// A twin that somebody placed by hand is left alone wherever it is.
using System;
using System.Collections.Generic;
using System.Linq;
using Game;
using Game.Buildings;
using Game.Common;
using Game.Net;
using Game.Objects;
using Game.Prefabs;
using Game.Tools;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine.Scripting;
using Building = Game.Buildings.Building;
using Edge = Game.Net.Edge;
using Transform = Game.Objects.Transform;

namespace Kalye
{
    public sealed partial class BillboardSystem : GameSystemBase
    {
        private const int AtOnce = 4, HighwaysEvery = 20;
        private const float Crossing = 24f, Wide = 30f, Sight = 90f, Apart = 30f;   // metres; a road with six lanes is 32 wide
        private const float SomeSeen = 0.6f, SomeRich = 0.3f;   // how many of those that could have one do

        private StreetSystem _street;
        private EntityQuery _buildings, _roads;
        private readonly Dictionary<int2, List<float2>> _highways = new Dictionary<int2, List<float2>>();
        private int _tick, _told;

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate();
            _street = World.GetOrCreateSystemManaged<StreetSystem>();
            _buildings = GetEntityQuery(ComponentType.ReadOnly<Building>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.ReadOnly<Transform>(), ComponentType.ReadOnly<BuildingCondition>(),
                ComponentType.Exclude<Deleted>(), ComponentType.Exclude<Destroyed>(), ComponentType.Exclude<Temp>(), ComponentType.Exclude<Abandoned>(), ComponentType.Exclude<Condemned>());
            _roads = GetEntityQuery(ComponentType.ReadOnly<Edge>(), ComponentType.ReadOnly<Road>(), ComponentType.ReadOnly<Curve>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Deleted>(), ComponentType.Exclude<Temp>());
        }

        public override int GetUpdateInterval(SystemUpdatePhase phase) => 512;

        [Preserve]
        protected override void OnUpdate()
        {
            var twins = _street.Twins; var kinds = _street.Kinds;
            if (twins.Count == 0) return;
            var plain = new List<(Entity e, Entity twin, float2 at, float3 front, float3 ahead, float width, bool rich, bool site)>(); var up = new List<float2>();
            using (var all = _buildings.ToEntityArray(Allocator.Temp))
                foreach (var e in all)
                {
                    var prefab = EntityManager.GetComponentData<PrefabRef>(e).m_Prefab; bool site = false;
                    if (EntityManager.HasComponent<UnderConstruction>(e))
                    {
                        var c = EntityManager.GetComponentData<UnderConstruction>(e); site = true;
                        if (c.m_NewPrefab != Entity.Null) prefab = c.m_NewPrefab;
                    }
                    if (!kinds.TryGetValue(prefab, out var kind)) continue;
                    var t = EntityManager.GetComponentData<Transform>(e);
                    if (kind.Ads) up.Add(t.m_Position.xz);
                    else if (twins.TryGetValue(prefab, out var twin))
                    {
                        float3 ahead = math.mul(t.m_Rotation, new float3(0f, 0f, 1f));
                        plain.Add((e, twin, t.m_Position.xz, t.m_Position + ahead * kind.Size.y * 0.5f, ahead, kind.Size.x, kind.Level >= 5, site));
                    }
                }
            if (plain.Count == 0) return;
            if (_tick++ % HighwaysEvery == 0) FindHighways();
            int standing = 0, sites = 0, right = 0;
            foreach (var b in plain.OrderBy(b => b.site ? 0 : 1).ThenBy(b => b.e.Index))
            {
                if (up.Any(o => math.distance(o, b.at) < Apart)) continue;   // one per corner is enough
                bool seen = Seen(b.e, b.front, b.ahead, b.width);
                // The same draw every time for the same spot, or sooner or later they would all have one.
                if (!seen && !b.rich || new Unity.Mathematics.Random(math.hash((int2)math.round(b.at)) | 1u).NextFloat() > (seen ? SomeSeen : SomeRich)) continue;
                right++;
                if (b.site) { var c = EntityManager.GetComponentData<UnderConstruction>(b.e); c.m_NewPrefab = b.twin; EntityManager.SetComponentData(b.e, c); sites++; }
                else if (standing < AtOnce) { EntityManager.AddComponentData(b.e, new UnderConstruction { m_NewPrefab = b.twin, m_Progress = byte.MaxValue }); standing++; }
                else continue;
                up.Add(b.at);
            }
            if (sites + standing > 0 && _told++ < 40) Mod.Log.Info($"Kalye: billboards go up on {standing} buildings and {sites} sites; {right} of {plain.Count} without one were drawn for it, {up.Count} up now.");
        }

        private bool Seen(Entity e, float3 front, float3 ahead, float width)
        {
            var road = EntityManager.GetComponentData<Building>(e).m_RoadEdge;
            if (road != Entity.Null && EntityManager.HasComponent<Edge>(road) && EntityManager.HasComponent<PrefabRef>(road))
            {
                var prefab = EntityManager.GetComponentData<PrefabRef>(road).m_Prefab;
                if (EntityManager.HasComponent<NetGeometryData>(prefab) && EntityManager.GetComponentData<NetGeometryData>(prefab).m_DefaultWidth >= Wide) return true;
                var ends = EntityManager.GetComponentData<Edge>(road);
                if (IsCrossing(ends.m_Start, front, width) || IsCrossing(ends.m_End, front, width)) return true;
            }
            // A highway somewhere out in front.
            var c = (int2)math.floor(front.xz / 100f);
            for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++)
                if (_highways.TryGetValue(c + new int2(x, y), out var list))
                    foreach (var h in list) { float2 to = h - front.xz; float far = math.length(to); if (far < Sight && math.dot(to, ahead.xz) > far * 0.5f) return true; }
            return false;
        }

        private bool IsCrossing(Entity node, float3 front, float width)
        {
            if (!EntityManager.HasComponent<Node>(node) || !EntityManager.HasBuffer<ConnectedEdge>(node) || math.distance(EntityManager.GetComponentData<Node>(node).m_Position.xz, front.xz) > width * 0.5f + Crossing) return false;
            int roads = 0;
            foreach (var c in EntityManager.GetBuffer<ConnectedEdge>(node, true))
                if (EntityManager.HasComponent<Road>(c.m_Edge) && EntityManager.HasComponent<Edge>(c.m_Edge)) { var q = EntityManager.GetComponentData<Edge>(c.m_Edge); if (q.m_Start == node || q.m_End == node) roads++; }
            return roads >= 3;
        }

        private void FindHighways()
        {
            _highways.Clear();
            using (var all = _roads.ToEntityArray(Allocator.Temp))
                foreach (var e in all)
                {
                    var prefab = EntityManager.GetComponentData<PrefabRef>(e).m_Prefab;
                    if (!EntityManager.HasComponent<RoadData>(prefab) || (EntityManager.GetComponentData<RoadData>(prefab).m_Flags & Game.Prefabs.RoadFlags.UseHighwayRules) == 0) continue;
                    var curve = EntityManager.GetComponentData<Curve>(e); int n = math.max(1, (int)(curve.m_Length / 25f));
                    for (int i = 0; i <= n; i++)
                    {
                        float2 p = Colossal.Mathematics.MathUtils.Position(curve.m_Bezier, i / (float)n).xz; var c = (int2)math.floor(p / 100f);
                        if (!_highways.TryGetValue(c, out var list)) _highways[c] = list = new List<float2>();
                        list.Add(p);
                    }
                }
        }
    }

    /// <summary>
    /// Billboards by hand, on roofs and walls. The game can snap an object to the surface of a building, but offers that only to things that hover;
    /// so a billboard counts as hovering for as long as it is in the player's hand, and as an ordinary object once it is up.
    /// </summary>
    public sealed partial class BillboardToolSystem : GameSystemBase
    {
        private ToolSystem _tools;
        private PrefabSystem _prefabs;
        private Entity _held;
        private EntityQuery _objects, _loose;

        internal bool Holding => _held != Entity.Null;

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate();
            _tools = World.GetOrCreateSystemManaged<ToolSystem>(); _prefabs = World.GetOrCreateSystemManaged<PrefabSystem>();
            _objects = GetEntityQuery(ComponentType.ReadOnly<PrefabData>(), ComponentType.ReadOnly<ObjectGeometryData>(), ComponentType.ReadOnly<PlaceableObjectData>());
            _loose = GetEntityQuery(ComponentType.ReadOnly<Game.Objects.Static>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Owner>(), ComponentType.Exclude<Temp>(), ComponentType.Exclude<Deleted>());
        }

        [Preserve]
        protected override void OnUpdate()
        {
            var p = _tools.activeTool is ObjectToolSystem ? _tools.activePrefab : null; var now = Entity.Null;
            if (Board(p)) _prefabs.TryGetEntity(p, out now);
            if (now == _held) return;
            Hover(_held, false); Hover(now, true); _held = now;
        }

        private static bool Ours(PrefabBase p) => p is StaticObjectPrefab && !(p is BuildingPrefab) && p.name.StartsWith("Kalye KLYBoard", StringComparison.Ordinal);

        private static bool Board(PrefabBase p) => Ours(p) || p is StaticObjectPrefab && !(p is BuildingPrefab) && p.name.StartsWith("Billboard", StringComparison.Ordinal);

        internal bool Board(Entity prefab) => _prefabs.TryGetPrefab(prefab, out PrefabBase p) && Board(p);

        // The game hides a loose object that touches a building as soon as anything near it changes. A board on a wall always touches one,
        // so it may not hide ours, nor those kinds of its own that hang somewhere in this city.
        [Preserve]
        protected override void OnGameLoadingComplete(Colossal.Serialization.Entities.Purpose purpose, GameMode mode)
        {
            base.OnGameLoadingComplete(purpose, mode);
            if (mode != GameMode.Game) return;
            int kept = 0; var seen = new HashSet<Entity>();
            using (var all = _objects.ToEntityArray(Unity.Collections.Allocator.Temp))
                foreach (var e in all) if (_prefabs.TryGetPrefab(e, out PrefabBase p) && Ours(p) && Keep(e)) kept++;
            using (var all = _loose.ToComponentDataArray<PrefabRef>(Unity.Collections.Allocator.Temp))
                foreach (var r in all) if (seen.Add(r.m_Prefab) && Board(r.m_Prefab) && Keep(r.m_Prefab)) kept++;
            Mod.Log.Info($"Kalye: {kept} kinds of billboard stay up on walls and roofs.");
        }

        internal bool Keep(Entity prefab)
        {
            if (!EntityManager.HasComponent<ObjectGeometryData>(prefab)) return false;
            var d = EntityManager.GetComponentData<ObjectGeometryData>(prefab); if ((d.m_Flags & Game.Objects.GeometryFlags.Overridable) == 0) return false;
            d.m_Flags &= ~Game.Objects.GeometryFlags.Overridable; EntityManager.SetComponentData(prefab, d); return true;
        }

        private void Hover(Entity prefab, bool on)
        {
            if (prefab == Entity.Null || !EntityManager.Exists(prefab) || !EntityManager.HasComponent<PlaceableObjectData>(prefab)) return;
            var d = EntityManager.GetComponentData<PlaceableObjectData>(prefab);
            d.m_Flags = on ? d.m_Flags | Game.Objects.PlacementFlags.Hovering : d.m_Flags & ~Game.Objects.PlacementFlags.Hovering;
            EntityManager.SetComponentData(prefab, d);
        }
    }

    /// <summary>
    /// A board on a wall or a roof always touches the building, and the game would refuse it for that. So just before the game checks what is being placed,
    /// the billboard under the cursor (for a random one: the one it shows now) gets the mark of things that collide with nothing, and just after, it loses it.
    /// Only that one kind, only for that moment: every other object and tool is checked as always.
    /// </summary>
    public sealed partial class BillboardCheckSystem : GameSystemBase
    {
        internal static readonly List<Entity> Marked = new List<Entity>();
        private BillboardToolSystem _tool;
        private EntityQuery _shown;

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate(); _tool = World.GetOrCreateSystemManaged<BillboardToolSystem>();
            _shown = GetEntityQuery(ComponentType.ReadOnly<Temp>(), ComponentType.ReadOnly<Updated>(), ComponentType.ReadOnly<Game.Objects.Static>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Owner>(), ComponentType.Exclude<Deleted>());
        }

        [Preserve]
        protected override void OnUpdate()
        {
            if (!_tool.Holding || _shown.IsEmptyIgnoreFilter) return;
            using (var temps = _shown.ToComponentDataArray<Temp>(Unity.Collections.Allocator.Temp))
            using (var refs = _shown.ToComponentDataArray<PrefabRef>(Unity.Collections.Allocator.Temp))
                for (int i = 0; i < refs.Length; i++)
                {
                    var e = refs[i].m_Prefab; if ((temps[i].m_Flags & TempFlags.Create) == 0 || Marked.Contains(e) || !_tool.Board(e) || !EntityManager.HasComponent<ObjectGeometryData>(e)) continue;
                    _tool.Keep(e); var d = EntityManager.GetComponentData<ObjectGeometryData>(e); if ((d.m_Flags & Game.Objects.GeometryFlags.Marker) != 0) continue;
                    d.m_Flags |= Game.Objects.GeometryFlags.Marker; EntityManager.SetComponentData(e, d); Marked.Add(e);
                }
        }
    }

    /// <summary>Takes the mark of <see cref="BillboardCheckSystem"/> off again.</summary>
    public sealed partial class BillboardCheckedSystem : GameSystemBase
    {
        [Preserve]
        protected override void OnUpdate()
        {
            if (BillboardCheckSystem.Marked.Count == 0) return;
            foreach (var e in BillboardCheckSystem.Marked)
            {
                if (!EntityManager.Exists(e)) continue;
                var d = EntityManager.GetComponentData<ObjectGeometryData>(e); d.m_Flags &= ~Game.Objects.GeometryFlags.Marker; EntityManager.SetComponentData(e, d);
            }
            BillboardCheckSystem.Marked.Clear();
        }
    }
}
