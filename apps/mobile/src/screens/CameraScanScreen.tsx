import React, { useState, useRef } from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { CameraView, useCameraPermissions } from 'expo-camera';
import { useNavigation, useRoute, RouteProp } from '@react-navigation/native';
import { RootStackParamList } from '../navigation/types';
import { DocumentScanType } from '../services/scanner';
import { useTheme, font } from '../theme';
import { Icon } from '../components/ui/Icon';
import { useLanguage } from '../hooks/useLanguage';
import { Badge } from '../components';
import { PermissionGate } from './camera/PermissionGate';
import { DocumentTypeTabs, ScanStatusOverlay, Viewfinder } from './camera/ScanOverlays';
import { cameraStyles as styles } from './camera/styles';
import { useScanUpload } from './camera/useScanUpload';
import { tr } from '../translations/tr';

type CameraRouteProp = RouteProp<RootStackParamList, 'CameraScan'>;

/** Document scanner: permission gate, live camera with framing guides, consent-gated
 *  shutter. Upload and navigation live in `useScanUpload`. */
export const CameraScanScreen: React.FC = () => {
  const navigation = useNavigation();
  const route = useRoute<CameraRouteProp>();
  const { colors, spacing, typography } = useTheme();
  const { t } = useLanguage();

  const [permission, requestPermission] = useCameraPermissions();
  const cameraRef = useRef<CameraView>(null);

  const [documentType, setDocumentType] = useState<DocumentScanType>(
    route.params?.documentType || 'bill'
  );
  const [flashOn, setFlashOn] = useState(false);
  const [isCameraReady, setIsCameraReady] = useState(false);
  // Opt-IN: the shutter stays disabled until the patient actively consents.
  const [consentGiven, setConsentGiven] = useState(false);
  const { isCapturing, uploadStatus, errorMessage, clearError, handleCapture } = useScanUpload(
    documentType,
    consentGiven,
    t.scanner.consentRequired
  );

  const capture = () =>
    handleCapture(
      cameraRef.current && isCameraReady ? () => cameraRef.current!.takePictureAsync({ quality: 0.85 }) : null
    );

  // 1-2. Permission loading, or permission denied / needed.
  if (!permission || !permission.granted) {
    return <PermissionGate loading={!permission} onRequest={requestPermission} onCancel={() => navigation.goBack()} />;
  }

  // 3. Active Real Hardware Camera View
  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.paletteMidnightNavy }]}>
      {/* Real Expo-Camera Hardware View */}
      <CameraView
        ref={cameraRef}
        style={StyleSheet.absoluteFill}
        facing="back"
        enableTorch={flashOn}
        onCameraReady={() => setIsCameraReady(true)}
      />

      {/* Top Controls Bar */}
      <View style={[styles.topBar, { paddingHorizontal: spacing.md }]}>
        <TouchableOpacity
          onPress={() => navigation.goBack()}
          accessible={true}
          accessibilityRole="button"
          accessibilityLabel={tr('Close scanner')}
          style={[styles.iconButton, { minHeight: spacing.minTouchTarget, minWidth: spacing.minTouchTarget }]}
        >
          <Icon name={{ image: 'close' }} size={20} color={colors.paletteWarmIvory} />
        </TouchableOpacity>

        <Badge label={tr('Your file is not kept')} variant="brand" />

        <TouchableOpacity
          onPress={() => setFlashOn((prev) => !prev)}
          accessible={true}
          accessibilityRole="button"
          accessibilityLabel={flashOn ? tr('Turn flash off') : tr('Turn flash on')}
          style={[styles.iconButton, { minHeight: spacing.minTouchTarget, minWidth: spacing.minTouchTarget }]}
        >
          <Icon name={{ image: 'sun' }} size={20} color={flashOn ? colors.paletteMutedSage : colors.paletteWarmIvory} style={{ opacity: flashOn ? 1 : 0.65 }} />
        </TouchableOpacity>
      </View>

      {/* A photo handed back to the opener makes no case, so its kind is not asked here. */}
      {!route.params?.captureOnly && <DocumentTypeTabs value={documentType} onChange={setDocumentType} />}
      <Viewfinder />

      {(isCapturing || uploadStatus || errorMessage) && (
        <ScanStatusOverlay uploadStatus={uploadStatus} errorMessage={errorMessage} onRetry={clearError} />
      )}

      {/* Bottom Shutter & Controls Section */}
      <View style={[styles.bottomControls, { paddingVertical: spacing.lg }]}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6, marginBottom: 16, paddingHorizontal: 16 }}>
          <Icon name={{ image: 'lock' }} size={13} color={colors.palettePaleSage} />
          <Text style={[styles.byodNotice, font('sans', '500'), { fontSize: typography.sizes.xs, marginBottom: 0, flexShrink: 1 }]}>
            {t.scanner.transientMemoryNotice}
          </Text>
        </View>

        <TouchableOpacity
          onPress={() => setConsentGiven((prev) => !prev)}
          accessible={true}
          accessibilityRole="checkbox"
          accessibilityState={{ checked: consentGiven }}
          accessibilityLabel={t.scanner.consentText}
          style={styles.consentRow}
        >
          <View
            style={[
              styles.consentBox,
              {
                borderColor: colors.paletteWarmIvory,
                backgroundColor: consentGiven ? colors.paletteWarmIvory : 'transparent',
              },
            ]}
          >
            {consentGiven ? <Icon name={{ image: 'check' }} size={14} color={colors.paletteDeepForest} /> : null}
          </View>
          <Text style={[styles.consentLabel, font('sans', '500'), { fontSize: typography.sizes.xs }]}>
            {t.scanner.consentText}
          </Text>
        </TouchableOpacity>
        <Text style={[styles.consentLabel, font('sans', '500'), { fontSize: typography.sizes.xs }]}>
          {tr('Someone seriously ill right now? Call 108 or 112. This app cannot help in an emergency.')}
        </Text>

        <TouchableOpacity
          onPress={capture}
          disabled={isCapturing || !consentGiven}
          accessible={true}
          accessibilityRole="button"
          accessibilityLabel={t.scanner.capture}
          style={[
            styles.shutterButton,
            {
              borderColor: colors.paletteWarmIvory,
              backgroundColor: isCapturing ? colors.paletteMutedSage : 'rgba(244, 241, 232, 0.2)',
              opacity: consentGiven ? 1 : 0.4,
            },
          ]}
        >
          <View style={[styles.shutterInner, { backgroundColor: colors.paletteWarmIvory }]} />
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
};
