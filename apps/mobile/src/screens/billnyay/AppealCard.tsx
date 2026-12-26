import React from 'react';
import { Share, StyleSheet, Text, View } from 'react-native';
import { useTheme } from '../../theme';
import { useLanguage } from '../../hooks/useLanguage';
import { Badge, Button, Card, CardTitle, Notice, StatementView } from '../../components';
import { BillNyayAppealResponse } from '../../api';
import { downloadCaseFile } from '../../api/download';
import { letterPath } from '../../shared/api-client';
import { tr } from '../../translations/tr';

/** The drafted appeal letter (5-agent pipeline, #18), its honesty notices, the attributed
 *  clinical statement (ADR-011), and the signed-PDF download and share actions. */
export const AppealCard: React.FC<{
  appealResult: BillNyayAppealResponse;
  caseId: string;
  onError: (message: string) => void;
}> = ({ appealResult, caseId, onError }) => {
  const { colors, spacing, typography } = useTheme();
  const m = useLanguage().t.modules.billnyay;
  // Written from the bill without AI: no appeal, no clinical reasoning.
  const kind = appealResult.letter_kind ?? 'insurer_denial_appeal';
  const toHospital = kind === 'hospital_bill_query';

  // Downloads the exact signed PDF the appeal drafted (#66) — served from stored
  // bytes, never regenerated, so it always matches what was hashed and signed.
  const handleDownloadAppealPdf = async () => {
    try {
      await downloadCaseFile(letterPath(caseId, 'pdf', kind), toHospital ? 'hospital_letter.pdf' : 'appeal.pdf');
    } catch (e) {
      onError(e instanceof Error ? e.message : tr('The PDF could not be downloaded.'));
    }
  };

  const handleShareAppeal = async () => {
    try {
      await Share.share({ message: appealResult.appeal_letter });
    } catch (e) {
      console.warn('Cannot share appeal letter:', e);
    }
  };

  return (
    <Card style={{ marginVertical: spacing.sm }}>
      <View style={[styles.header, { marginBottom: spacing.sm }]}>
        <CardTitle>{toHospital ? tr('Letter to the hospital') : m.appealTitle}</CardTitle>
        <Badge
          label={appealResult.status === 'approve' ? m.appealApprove : m.appealNeedsRevision}
          variant={appealResult.status === 'approve' ? 'success' : 'warning'}
        />
      </View>

      {appealResult.ai_draft_blocked && (
        <Notice tone="warning">
          {tr('The AI draft was discarded because it contained details that are not in your documents. This is the standard letter instead. Add your own facts before sending.')}
        </Notice>
      )}
      {toHospital && (
        <Notice tone="info">
          {tr('Written from your bill, without AI. Check each point against the bill, then add your name, the date and the bill number before sending.')}
        </Notice>
      )}
      {!toHospital && !appealResult.llm_backed && !appealResult.ai_draft_blocked && (
        <Notice tone="warning">{m.appealTemplateNotice}</Notice>
      )}
      {appealResult.llm_backed && (
        <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs, marginBottom: spacing.sm }}>
          {m.appealLlmBacked}
        </Text>
      )}
      {!appealResult.denial_facts_extracted && !toHospital && (
        <Notice tone="warning">{m.appealFactsNotExtracted}</Notice>
      )}

      <Text
        style={{ color: colors.textPrimary, fontSize: typography.sizes.sm, lineHeight: 20, marginBottom: spacing.sm }}
      >
        {appealResult.appeal_letter}
      </Text>

      {/* ADR-011: attached verbatim when it exists; its absence is stated, never implied away. */}
      {appealResult.human_clinical_statement_attached ? (
        appealResult.clinical_statements.map((s) => <StatementView key={s.statement_id} statement={s} />)
      ) : toHospital ? null : (
        <Notice tone="warning">
          {tr("No statement from a named clinician is attached. Clinical reasoning in this letter is general, software-drafted reasoning — not a doctor's opinion. (This note is for you; it is not in the PDF.)")}
        </Notice>
      )}
      <Text style={{ color: colors.textMuted, fontSize: typography.sizes.xs, marginBottom: spacing.sm }}>
        {tr("The PDF is re-generated whenever a clinician's statement changes — download it again right before sending.")}
      </Text>

      <View style={{ gap: spacing.xs }}>
        <Button title={toHospital ? tr('Download the letter as a PDF') : m.downloadAppealPdf} onPress={handleDownloadAppealPdf} variant="outline" />
        <Button title={toHospital ? tr('Share the letter') : m.shareAppealBtn} onPress={handleShareAppeal} variant="outline" />
      </View>
    </Card>
  );
};

const styles = StyleSheet.create({
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  cardTitle: { fontWeight: '600' },
});
