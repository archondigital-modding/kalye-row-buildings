// No two of the same building next to each other. The game picks every plot on its own, and streets of twins come out of that.
// A new building is a construction site for a while, and the game lets a site finish as another building than the one it started as;
// that is also how buildings level up. So: when a Kalye building finds its twin next door, it becomes another one on the same lot.
// Twins that stand already are rebuilt too, a few at a time. The people inside stay.
using System;
using System.Collections.Generic;
using System.Linq;
using Game;
using Game.Buildings;
using Game.Common;
using Game.Objects;
using Game.Prefabs;
using Game.Tools;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine.Scripting;

namespace Kalye
{
    public sealed partial class NeighbourSystem : GameSystemBase
    {
        private const int AtOnce = 6;   // standing twins rebuilt per look, so that a city does not change all at once

        /// <summary>What the building shows to the street, whatever its lot, yard and level.</summary>
        internal struct Kind { public string Front, Lot; public int Level; public bool Club, Part, Ads; public float2 Size; }

        // Read-only: only report generated garage lanes owned by an actual Kalye Discovery.
        private EntityQuery _discoveryLanes;
        private int _discoveryTicks, _lastGarageCapacity = -1;
        private void CheckDiscovery(Entity club)
        {
            if (_lastGarageCapacity == 200 || _discoveryTicks >= 256 || ++_discoveryTicks % 16 != 0) return;
            int count = 0, capacity = 0;
            using (var lanes = _discoveryLanes.ToEntityArray(Allocator.Temp))
            {
                foreach (var lane in lanes)
                {
                    var owner = lane;
                    for (int i = 0; i < 8 && owner != Entity.Null && EntityManager.Exists(owner) && EntityManager.HasComponent<Game.Common.Owner>(owner); ++i)
                    {
                        owner = EntityManager.GetComponentData<Game.Common.Owner>(owner).m_Owner;
                        if (owner != club) continue;
                        capacity += EntityManager.GetComponentData<Game.Net.GarageLane>(lane).m_VehicleCapacity;
                        ++count;
                        break;
                    }
                }
            }
            if (capacity == _lastGarageCapacity) return;
            _lastGarageCapacity = capacity;
            try
            {
                // What the game actually made of this club: its spawn locations, and the connection lanes it owns.
                var prefabs = World.GetOrCreateSystemManaged<PrefabSystem>(); var parts = new List<string>(); int inside = 0, parking = 0;
                if (EntityManager.HasBuffer<SpawnLocationElement>(club))
                    using (var spots = EntityManager.GetBuffer<SpawnLocationElement>(club, true).ToNativeArray(Allocator.Temp))
                        foreach (var s in spots)
                        {
                            string n = "?";
                            if (EntityManager.HasComponent<PrefabRef>(s.m_SpawnLocation) && prefabs.TryGetPrefab<PrefabBase>(EntityManager.GetComponentData<PrefabRef>(s.m_SpawnLocation), out var made)) n = made.name;
                            parts.Add(s.m_Type + ":" + n);
                        }
                if (EntityManager.HasBuffer<Game.Net.SubLane>(club))
                    using (var own = EntityManager.GetBuffer<Game.Net.SubLane>(club, true).ToNativeArray(Allocator.Temp))
                        foreach (var l in own)
                            if (EntityManager.HasComponent<Game.Net.ConnectionLane>(l.m_SubLane))
                            {
                                inside++;
                                if ((EntityManager.GetComponentData<Game.Net.ConnectionLane>(l.m_SubLane).m_Flags & Game.Net.ConnectionLaneFlags.Parking) != 0) parking++;
                            }
                Mod.Log.Info($"Kalye Discovery detail: {parts.Count} spawn locations [{string.Join(", ", parts.GroupBy(x => x).Select(g => g.Count() + "x " + g.Key))}]; {inside} connection lanes of its own, {parking} of them for parking.");
            }
            catch (Exception x) { Mod.Log.Warn("Kalye Discovery detail failed: " + x.Message); }
            Mod.Log.Info($"Kalye Discovery audit: {count} owned garage lane(s), reported capacity {capacity}/200. Check live arrivals and departures separately.");
            if (capacity != 200) Mod.Log.Warn("Kalye Discovery: expected garage capacity not confirmed. Inspect the lane ownership chain and parking connection in the editor.");
        }

        private StreetSystem _street;
        private EntityQuery _buildings;
        private int _told;

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate();
            _street = World.GetOrCreateSystemManaged<StreetSystem>();
            _discoveryLanes = GetEntityQuery(ComponentType.ReadOnly<Game.Net.GarageLane>(), ComponentType.ReadOnly<Game.Common.Owner>(),
                ComponentType.Exclude<Temp>(), ComponentType.Exclude<Deleted>());
            _buildings = GetEntityQuery(ComponentType.ReadOnly<Building>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.ReadOnly<Transform>(), ComponentType.ReadOnly<BuildingCondition>(),
                ComponentType.Exclude<Deleted>(), ComponentType.Exclude<Destroyed>(), ComponentType.Exclude<Temp>(), ComponentType.Exclude<Abandoned>(), ComponentType.Exclude<Condemned>());
        }

        public override int GetUpdateInterval(SystemUpdatePhase phase) => 128;

        [Preserve]
        protected override void OnUpdate()
        {
            var kinds = _street.Kinds;
            if (kinds.Count == 0) return;
            var found = new List<(Entity e, Transform at, Kind kind, bool site)>();
            using (var all = _buildings.ToEntityArray(Allocator.Temp))
                foreach (var e in all)
                {
                    var prefab = EntityManager.GetComponentData<PrefabRef>(e).m_Prefab; bool site = false;
                    if (EntityManager.HasComponent<UnderConstruction>(e))
                    {
                        var c = EntityManager.GetComponentData<UnderConstruction>(e); site = true;
                        if (c.m_NewPrefab != Entity.Null) prefab = c.m_NewPrefab;   // what it is going to be
                    }
                    if (kinds.TryGetValue(prefab, out var kind))
                    {
                        if (!site && kind.Front == "KLYDisko03") CheckDiscovery(e);
                        found.Add((e, EntityManager.GetComponentData<Transform>(e), kind, site));
                    }
                }
            if (found.Count == 0) return;

            var cells = new Dictionary<int2, List<int>>();
            for (int i = 0; i < found.Count; i++)
            {
                var c = (int2)math.floor(found[i].at.m_Position.xz / 32f);
                if (!cells.TryGetValue(c, out var list)) cells[c] = list = new List<int>();
                list.Add(i);
            }
            IEnumerable<int> NextTo(int i)
            {
                var c = (int2)math.floor(found[i].at.m_Position.xz / 32f);
                for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++)
                    if (cells.TryGetValue(c + new int2(x, y), out var list)) foreach (int j in list) if (j != i && Touch(found[i].at, found[i].kind, found[j].at, found[j].kind)) yield return j;
            }

            int rebuilt = 0, changed = 0, twins = 0, parts = 0;
            // Sites first: changing those costs nothing.
            foreach (int i in Enumerable.Range(0, found.Count).OrderBy(i => found[i].site ? 0 : 1).ThenBy(i => found[i].e.Index))
            {
                var me = found[i]; var around = NextTo(i).ToList();
                if (me.kind.Part) parts++; else if (around.Any(j => found[j].kind.Front == me.kind.Front)) twins++; else continue;
                if (!me.site && !me.kind.Part && rebuilt >= AtOnce) continue;
                var taken = new HashSet<string>(around.Select(j => found[j].kind.Front), StringComparer.Ordinal);
                // Next but one as well, if there is enough to choose from.
                var near = new HashSet<string>(around.SelectMany(NextTo).Select(j => found[j].kind.Front), StringComparer.Ordinal);
                var may = kinds.Where(k => k.Value.Lot == me.kind.Lot && k.Value.Level == me.kind.Level && !k.Value.Part && !k.Value.Ads && !taken.Contains(k.Value.Front)
                    && (me.site || k.Value.Club == me.kind.Club)).ToList();   // the shop in a standing one must still be able to sell its goods
                if (may.Count == 0) continue;
                var best = may.Where(k => !near.Contains(k.Value.Front)).ToList(); if (best.Count > 0) may = best;
                var pick = may.OrderBy(k => k.Key.Index).ElementAt((int)(new Unity.Mathematics.Random((uint)me.e.Index * 7919u + 1u).NextUInt() % (uint)may.Count));
                if (me.site) { var c = EntityManager.GetComponentData<UnderConstruction>(me.e); c.m_NewPrefab = pick.Key; EntityManager.SetComponentData(me.e, c); changed++; }
                else { EntityManager.AddComponentData(me.e, new UnderConstruction { m_NewPrefab = pick.Key, m_Progress = byte.MaxValue }); rebuilt++; }
                found[i] = (me.e, me.at, pick.Value, true);
            }
            if (changed + rebuilt > 0 && _told++ < 40) Mod.Log.Info($"Kalye: {found.Count} buildings, {twins} beside a twin{(parts > 0 ? $", {parts} no longer built" : "")}: {changed} sites and {rebuilt} standing ones become something else.");
        }

        /// <summary>Side by side along the same street, or around the same corner.</summary>
        private static bool Touch(Transform a, Kind ka, Transform b, Kind kb)
        {
            float3 to = math.mul(math.inverse(a.m_Rotation), b.m_Position - a.m_Position);
            // Lots of different depth line up at the street, which is at +z.
            float3 face = math.mul(math.inverse(a.m_Rotation), math.mul(b.m_Rotation, new float3(0f, 0f, 1f)));
            if (face.z > 0.7f) { to.z += (kb.Size.y - ka.Size.y) * 0.5f; return math.abs(to.x) <= (ka.Size.x + kb.Size.x) * 0.5f + 6f && math.abs(to.z) < 8f; }
            if (math.abs(face.x) > 0.7f) return math.abs(to.x) <= (ka.Size.x + kb.Size.y) * 0.5f + 3f && math.abs(to.z) <= (ka.Size.y + kb.Size.x) * 0.5f + 3f;
            return false;
        }
    }
}
