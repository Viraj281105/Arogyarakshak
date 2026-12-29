// babel-preset-expo only. react-native-reanimated is not a dependency (the motion system uses
// React Native's Animated; see docs/development/performance-budgets.md). If it is ever re-added,
// babel-preset-expo applies its plugin itself: do not list the plugin here as well.
const { packTranslations } = require('./scripts/pack-translations');
const { leaveOutParts } = require('./scripts/leave-out-parts');

module.exports = function (api) {
  api.cache(true);
  return { presets: ['babel-preset-expo'], plugins: [packTranslations, leaveOutParts] };
};
