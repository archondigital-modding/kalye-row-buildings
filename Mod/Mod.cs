// Kalye: Manila row buildings with a mixed zone of their own.
using System;
using Colossal.Logging;
using Game;
using Game.Modding;

namespace Kalye
{
    public sealed class Mod : IMod
    {
        public static readonly ILog Log = LogManager.GetLogger(nameof(Kalye)).SetShowsErrorsInUI(false);

        public void OnLoad(UpdateSystem updateSystem)
        {
            Log.Info($"Kalye {typeof(Mod).Assembly.GetName().Version} loading");
            // Prefabs made at run time must be there before the game initialises new prefabs in the same phase.
            try { updateSystem.UpdateBefore<StreetSystem, Game.Prefabs.PrefabInitializeSystem>(SystemUpdatePhase.PrefabUpdate); }
            catch (Exception e) { Log.Error(e, "Kalye could not start"); }
        }

        public void OnDispose() => Texts.Remove();
    }
}
