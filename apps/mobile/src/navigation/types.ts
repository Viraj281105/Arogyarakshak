import { NavigatorScreenParams } from '@react-navigation/native';
import { DocumentScanType } from '../services/scanner';

export type BottomTabParamList = {
  Home: undefined;
  BillNyay: { caseId?: string; scanCompleted?: boolean } | undefined;
  DaaviSetu: { caseId?: string; scanCompleted?: boolean } | undefined;
  /** `handedOver`: when DaaviSetu put the details of a refused request into the case, so they are read again. */
  BimaNyay: { caseId?: string; scanCompleted?: boolean; handedOver?: number } | undefined;
  SchemeSetu: undefined;
  DawaCheck: { caseId?: string; scanCompleted?: boolean } | undefined;
};

export type RootStackParamList = {
  MainTabs: NavigatorScreenParams<BottomTabParamList>;
  CameraScan: {
    documentType?: DocumentScanType;
    onScanComplete?: (doc: any) => void;
    /** Tab to return to after upload; overrides the documentType default. */
    returnTo?: 'BillNyay' | 'DaaviSetu' | 'BimaNyay' | 'DawaCheck';
    /**
     * Take one photo and hand it back through `onCaptured` WITHOUT creating a case or uploading anything. The
     * caller owns the file and must delete it. Used to read a rejection letter (ADR-038).
     */
    captureOnly?: boolean;
    onCaptured?: (photo: { uri: string; mimeType: string }) => void;
  };
};
