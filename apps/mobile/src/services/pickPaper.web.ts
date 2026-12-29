import { chosenPaper, PAPER_TYPES, type Paper } from './paper';

/** The browser preview's file chooser. */
export function pickPaper(): Promise<Paper | null> {
  return new Promise((resolve) => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = Object.values(PAPER_TYPES).join(',');
    input.oncancel = () => resolve(null);
    input.onchange = () => {
      const file = input.files?.[0];
      resolve(file ? chosenPaper({ uri: URL.createObjectURL(file), type: file.type, extension: file.name.slice(file.name.lastIndexOf('.')), size: file.size }, false) : null);
    };
    input.click();
  });
}
