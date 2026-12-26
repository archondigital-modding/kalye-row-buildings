using System.Collections.Generic;
using Colossal.Localization;
using Game.SceneFlow;

namespace Kalye
{
    internal static class Texts
    {
        private static readonly List<KeyValuePair<string, MemorySource>> Added = new List<KeyValuePair<string, MemorySource>>();

        /// <summary>English in every language of the game.</summary>
        public static void Add(Dictionary<string, string> texts)
        {
            var manager = GameManager.instance?.localizationManager;
            if (manager == null) return;
            Remove();
            foreach (var locale in manager.GetSupportedLocales())
            {
                var source = new MemorySource(texts);
                manager.AddSource(locale, source);
                Added.Add(new KeyValuePair<string, MemorySource>(locale, source));
            }
        }

        public static void Remove()
        {
            var manager = GameManager.instance?.localizationManager;
            if (manager != null) foreach (var a in Added) manager.RemoveSource(a.Key, a.Value);
            Added.Clear();
        }
    }
}
