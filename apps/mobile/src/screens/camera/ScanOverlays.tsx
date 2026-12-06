import React from 'react';
import { ActivityIndicator, Text, TouchableOpacity, View } from 'react-native';
import { useTheme, font } from '../../theme';
import { Icon } from '../../components/ui/Icon';
import { useLanguage } from '../../hooks/useLanguage';
import { Button } from '../../components';
import { DocumentScanType } from '../../services/scanner';
import { cameraStyles as styles } from './styles';
import { tr } from '../../translations/tr';

/** Bill / denial letter / prescription selector over the camera view. */
export const DocumentTypeTabs: React.FC<{ value: DocumentScanType; onChange: (type: DocumentScanType) => void }> = ({ value, onChange }) => {
  const { colors, spacing } = useTheme();
  const { t } = useLanguage();
  return (
    <View style={[styles.typeSelector, { paddingHorizontal: spacing.md }]}>
      {(['bill', 'denial', 'prescription'] as DocumentScanType[]).map((type) => {
        const isActive = value === type;
        const label =
          type === 'bill'
            ? t.scanner.billMode
            : type === 'denial'
            ? t.scanner.denialMode
            : t.scanner.prescriptionMode;

        return (
          <TouchableOpacity
            key={type}
            onPress={() => onChange(type)}
            style={[
              styles.typeTab,
              {
                backgroundColor: isActive ? colors.paletteWarmIvory : 'rgba(20, 47, 43, 0.72)',
                borderColor: isActive ? colors.paletteWarmIvory : 'rgba(244, 241, 232, 0.28)',
                minHeight: spacing.minTouchTarget,
              },
            ]}
          >
            <Text
              style={[
                styles.typeTabText,
                font('sans', isActive ? '700' : '500'),
                { color: isActive ? colors.paletteDeepForest : colors.paletteWarmIvory },
              ]}
            >
              {label}
            </Text>
          </TouchableOpacity>
        );
      })}
    </View>
  );
};

/** Dashed document frame with corner guides and the framing instruction. */
export const Viewfinder: React.FC = () => {
  const { colors, typography } = useTheme();
  const { t } = useLanguage();
  const guide = colors.paletteWarmIvory;
  return (
    <View style={styles.viewfinderContainer}>
      <View style={[styles.viewfinderFrame, { borderColor: guide }]}>
        {/* Corner Guidemarks */}
        <View style={[styles.cornerTL, { borderColor: guide }]} />
        <View style={[styles.cornerTR, { borderColor: guide }]} />
        <View style={[styles.cornerBL, { borderColor: guide }]} />
        <View style={[styles.cornerBR, { borderColor: guide }]} />

        <Text style={[styles.frameInstruction, font('sans', '600'), { fontSize: typography.sizes.xs }]}>
          {t.scanner.instruction}
        </Text>
      </View>
    </View>
  );
};

/** Upload progress or the failure (with retry) over the camera view. */
export const ScanStatusOverlay: React.FC<{ uploadStatus: string | null; errorMessage: string | null; onRetry: () => void }> = ({
  uploadStatus,
  errorMessage,
  onRetry,
}) => {
  const { colors, spacing, typography } = useTheme();
  const { t } = useLanguage();
  return (
    <View style={[styles.statusOverlay, { backgroundColor: colors.paletteDeepForest }]}>
      {errorMessage ? (
        <View style={{ alignItems: 'center', padding: spacing.md }}>
          <Icon name={{ image: 'warning' }} size={30} color={colors.paletteWarmIvory} style={{ marginBottom: spacing.xs }} />
          <Text style={[font('sans', '700'), { color: colors.paletteWarmIvory, fontSize: typography.sizes.sm, textAlign: 'center' }]}>
            {errorMessage}
          </Text>
          <Button
            title={tr('Retry Scan')}
            onPress={onRetry}
            variant="primary"
            size="sm"
            style={{ marginTop: spacing.md }}
          />
        </View>
      ) : (
        <View style={{ alignItems: 'center', padding: spacing.md }}>
          <ActivityIndicator size="large" color={colors.paletteMutedSage} />
          <Text style={[font('sans', '700'), { color: colors.paletteWarmIvory, marginTop: spacing.sm, fontSize: typography.sizes.sm, textAlign: 'center' }]}>
            {uploadStatus || t.scanner.process}
          </Text>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6, marginTop: 6 }}>
            <Icon name={{ image: 'lock' }} size={13} color={colors.paletteMutedSage} />
            <Text style={[font('sans', '500'), { color: colors.paletteMutedSage, fontSize: typography.sizes.xs }]}>
              {tr('BYOD Policy: Processed transiently in RAM')}
            </Text>
          </View>
        </View>
      )}
    </View>
  );
};
