import { File } from 'expo-file-system';
import { Platform } from 'react-native';
import { chosenPaper, PAPER_TYPES, type Paper } from './paper';

/** The phone's own file chooser. Null when nothing was chosen. iOS hands over a copy, Android the file itself. */
export async function pickPaper(): Promise<Paper | null> {
  const { result } = await File.pickFileAsync({ mimeTypes: Object.keys(PAPER_TYPES) });
  return result && chosenPaper(result, Platform.OS === 'ios');
}
