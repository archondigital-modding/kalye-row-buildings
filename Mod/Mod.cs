// Kalye: Manila row buildings with a mixed zone of their own.
using System;
using System.IO;
using Colossal.Logging;
using Colossal.UI;
using Game;
using Game.Modding;
using Game.SceneFlow;

namespace Kalye
{
    public sealed class Mod : IMod
    {
        public static readonly ILog Log = LogManager.GetLogger(nameof(Kalye)).SetShowsErrorsInUI(false);

        /// <summary>The picture on the zone's button, or null to keep the game's own.</summary>
        public static string Icon { get; private set; }

        public void OnLoad(UpdateSystem updateSystem)
        {
            Log.Info($"Kalye {typeof(Mod).Assembly.GetName().Version} loading");
            try
            {
                if (GameManager.instance.modManager.TryGetExecutableAsset(this, out var asset))
                {
                    string folder = Path.GetDirectoryName(asset.path);
                    if (File.Exists(Path.Combine(folder, "Kalye.svg"))) { UIManager.defaultUISystem.AddHostLocation("kalye", folder, false); Icon = "coui://kalye/Kalye.svg"; }
                }
            }
            catch (Exception e) { Log.Warn(e, "no picture for the zone button"); }
            // Prefabs made at run time must be there before the game initialises new prefabs in the same phase.
            try { updateSystem.UpdateBefore<StreetSystem, Game.Prefabs.PrefabInitializeSystem>(SystemUpdatePhase.PrefabUpdate); }
            catch (Exception e) { Log.Error(e, "Kalye could not start"); }
            try { updateSystem.UpdateAt<BillboardSystem>(SystemUpdatePhase.GameSimulation); updateSystem.UpdateAt<BillboardToolSystem>(SystemUpdatePhase.PreTool);
                  updateSystem.UpdateBefore<BillboardCheckSystem, Game.Tools.ValidationSystem>(SystemUpdatePhase.ModificationEnd); updateSystem.UpdateAfter<BillboardCheckedSystem, Game.Tools.ValidationSystem>(SystemUpdatePhase.ModificationEnd); }
            catch (Exception e) { Log.Error(e, "Kalye cannot put up billboards"); }
            try { updateSystem.UpdateAt<NeighbourSystem>(SystemUpdatePhase.GameSimulation); }
            catch (Exception e) { Log.Error(e, "Kalye cannot keep twins apart"); }
        }

        public void OnDispose() => Texts.Remove();
    }
}
