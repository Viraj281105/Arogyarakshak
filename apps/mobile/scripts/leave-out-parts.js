// Build step (babel.config.js): leaves parts of React Native and Expo that this app never uses out of the release bundle.
//
// React Native offers each part through a getter that loads it on first use. An unused part therefore never runs, but
// Metro still puts it in the bundle, because it cannot tell that nobody asks for it. This step removes those getters.
//
// To use a part that is listed here, delete its name from the list; the build stops with this advice if code asks for one.
// Metro keeps the files it has already built: after a change here, start it once with --clear.

const DRAWER = ['DrawerActions', 'DrawerRouter'];
const navigation = (name) => new RegExp(String.raw`[\\/]@react-navigation[\\/]${name}[\\/]lib[\\/]module[\\/]index\.js$`);

/** Module -> its file, and the parts that nothing in the bundle uses. `reExports`: the lines of that file that offer them. */
const LEFT_OUT = {
  'react-native': {
    file: /[\\/]node_modules[\\/]react-native[\\/]index\.js$/,
    parts: [
      'ActionSheetIOS', 'Button', 'Clipboard', 'DrawerLayoutAndroid', 'FlatList', 'InputAccessoryView', 'KeyboardAvoidingView',
      'LayoutAnimation', 'PanResponder', 'PermissionsAndroid', 'ProgressBarAndroid', 'PushNotificationIOS', 'SafeAreaView',
      'SectionList', 'Settings', 'ToastAndroid', 'Touchable', 'TouchableHighlight', 'TouchableNativeFeedback',
      'TouchableWithoutFeedback', 'UTFSequence', 'Vibration', 'VirtualViewMode', 'VirtualizedList', 'VirtualizedSectionList',
      'experimental_LayoutConformance', 'unstable_DEFAULT_INITIAL_NUM_TO_RENDER', 'unstable_VirtualArray',
      'unstable_VirtualColumn', 'unstable_VirtualColumnGenerator', 'unstable_VirtualRow', 'unstable_VirtualView',
      'unstable_createVirtualCollectionView', 'unstable_getScrollParent', 'useAnimatedColor', 'useAnimatedValueXY',
    ],
  },
  '@react-native/virtualized-lists': {
    file: /[\\/]@react-native[\\/]virtualized-lists[\\/]index\.js$/,
    parts: ['FillRateHelper', 'ViewabilityHelper', 'VirtualizedList', 'VirtualizedSectionList'],
  },
  // Not imported by this name: `Animated` is a part of react-native and its own file inside it.
  Animated: {
    file: /[\\/]react-native[\\/]Libraries[\\/]Animated[\\/]AnimatedExports\.js$/,
    parts: ['FlatList', 'SectionList'],
  },
  // Expo's old file functions under their old name. Each one only throws and says to use 'expo-file-system/legacy', which stays.
  'expo-file-system': {
    file: /[\\/]expo-file-system[\\/]build[\\/]index\.js$/,
    reExports: ['./legacyWarnings'],
    parts: [
      'getInfoAsync', 'readAsStringAsync', 'getContentUriAsync', 'writeAsStringAsync', 'deleteAsync',
      'deleteLegacyDocumentDirectoryAndroid', 'moveAsync', 'copyAsync', 'makeDirectoryAsync', 'readDirectoryAsync',
      'getFreeDiskStorageAsync', 'getTotalDiskCapacityAsync', 'downloadAsync', 'uploadAsync', 'createDownloadResumable', 'createUploadTask',
    ],
  },
  // Receiving files that another app shares. This app only sends.
  'expo-sharing': { file: /[\\/]expo-sharing[\\/]build[\\/]index\.js$/, reExports: ['./useIncomingShare'], parts: ['useIncomingShare'] },
  // The drawer menu, and navigation described as one fixed object. `native` passes on all of `core`, and `core` all of `routers`.
  '@react-navigation/routers': { file: navigation('routers'), reExports: ['./DrawerRouter.js'], parts: DRAWER },
  '@react-navigation/core': { file: navigation('core'), reExports: [], parts: DRAWER },
  '@react-navigation/native': {
    file: navigation('native'),
    reExports: ['./createStandardNavigationFactories.js', './createStaticNavigation.js', './useScrollToTop.js'],
    parts: [...DRAWER, 'createStandardNavigationFactories', 'createStaticNavigation', 'useScrollToTop'],
  },
};

const isType = (node) => node.importKind === 'type' || node.importKind === 'typeof';
const nameOf = (node) => node.name ?? node.value;

/** Removes the getters, and stops the build when one is no longer there. */
function removeParts(program, parts) {
  const missing = new Set(parts);
  program.traverse({
    ObjectMethod(path) {
      if (path.node.kind === 'get' && missing.delete(nameOf(path.node.key))) path.remove();
    },
    // Object.defineProperty(module.exports, 'Touchable', { get() { ... } })
    ExpressionStatement(path) {
      const { expression } = path.node;
      const isDefinition = expression.type === 'CallExpression' && expression.callee.property?.name === 'defineProperty';
      if (isDefinition && missing.delete(expression.arguments[1].value)) path.remove();
    },
  });
  if (missing.size) {
    throw program.buildCodeFrameError(`This module no longer offers ${[...missing].join(', ')}. Update the list in scripts/leave-out-parts.js.`);
  }
}

/** Removes the line that passes on a file with unused parts. Stops the build when that line is gone, or offers a part not listed. */
function removeReExport(program, source, parts) {
  const line = program.get('body').find((path) => /^Export(All|Named)Declaration$/.test(path.type) && path.node.source?.value === source);
  if (!line) throw program.buildCodeFrameError(`This module no longer offers ${source}. Update the list in scripts/leave-out-parts.js.`);
  const unlisted = (line.node.specifiers ?? []).map((s) => nameOf(s.exported)).filter((name) => !parts.includes(name));
  if (unlisted.length) throw line.buildCodeFrameError(`${source} also offers ${unlisted.join(', ')}. Update the list in scripts/leave-out-parts.js.`);
  line.remove();
}

/** Stops the build when a file asks for a part that is left out, or uses a module in a way that hides what it asks for. */
function checkUses(program) {
  const refuse = (path, part, module) => {
    throw path.buildCodeFrameError(
      part
        ? `"${part}" of ${module} is left out of the release build. To use it, delete it from the list in scripts/leave-out-parts.js.`
        : `Name the parts of ${module} that this file uses. scripts/leave-out-parts.js cannot check them here.`,
    );
  };
  const check = (path, part, module) => {
    if (part === undefined || LEFT_OUT[module].parts.includes(part)) refuse(path, part, module);
  };
  /** `holder` stands for the whole module; look at what is read from it. */
  const checkHolder = (holder, module) => {
    const { parentPath: parent } = holder;
    if (parent.isMemberExpression() && holder.key === 'object') {
      const { property, computed } = parent.node;
      check(parent, computed ? property.value : property.name, module);
    } else if (parent.isVariableDeclarator() && parent.get('id').isObjectPattern()) {
      for (const p of parent.get('id.properties')) check(p, p.isObjectProperty() && !p.node.computed ? nameOf(p.node.key) : undefined, module);
    } else if (parent.isVariableDeclarator() && parent.get('id').isIdentifier()) {
      parent.scope.getBinding(parent.node.id.name).referencePaths.forEach((use) => checkHolder(use, module));
    } else if (/^TS(As|Satisfies|NonNull)|^TypeCast|^AsExpression/.test(parent.type)) {
      checkHolder(parent, module);
    } else if (!parent.isExpressionStatement()) {
      refuse(holder, undefined, module);
    }
  };
  const guarded = (source) => (source && Object.hasOwn(LEFT_OUT, source.value) ? source.value : undefined);

  program.traverse({
    ImportDeclaration(path) {
      const module = guarded(path.node.source);
      if (!module || isType(path.node)) return;
      for (const specifier of path.get('specifiers')) {
        if (isType(specifier.node)) continue;
        if (specifier.isImportSpecifier()) check(specifier, nameOf(specifier.node.imported), module);
        else program.scope.getBinding(specifier.node.local.name).referencePaths.forEach((use) => checkHolder(use, module));
      }
    },
    'ExportNamedDeclaration|ExportAllDeclaration'(path) {
      const module = guarded(path.node.source);
      if (!module || path.node.exportKind === 'type') return;
      if (path.isExportAllDeclaration()) refuse(path, undefined, module);
      for (const specifier of path.get('specifiers')) check(specifier, specifier.node.local && nameOf(specifier.node.local), module);
    },
    CallExpression(path) {
      const { callee, arguments: args } = path.node;
      const module = callee.type === 'Identifier' && callee.name === 'require' && guarded(args[0]);
      if (module) checkHolder(path, module);
    },
    MemberExpression(path) {
      const { object, property } = path.node;
      if (object.type === 'Identifier' && object.name === 'Animated' && LEFT_OUT.Animated.parts.includes(nameOf(property))) refuse(path, nameOf(property), 'Animated');
    },
  });
}

/** Babel plugin. A development build keeps every part, but this project's own code is checked there too. */
function leaveOutParts() {
  return {
    visitor: {
      Program(program, { filename = '', file }) {
        const { isDev, platform } = file.opts.caller ?? {};
        if (platform === 'web') return; // react-native-web stands in for React Native there
        const module = Object.values(LEFT_OUT).find((m) => m.file.test(filename));
        if (module) {
          if (isDev) return;
          if (module.reExports) module.reExports.forEach((source) => removeReExport(program, source, module.parts));
          else removeParts(program, module.parts);
        } else if (/react-native|Animated|expo-file-system|expo-sharing|@react-navigation/.test(file.code) && !(isDev && /[\\/]node_modules[\\/]/.test(filename))) {
          checkUses(program);
        }
      },
    },
  };
}

module.exports = { LEFT_OUT, leaveOutParts };
