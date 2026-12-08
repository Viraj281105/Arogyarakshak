/**
 * From Expo SDK 54, the file-system functions (deleteAsync, downloadAsync, cacheDirectory) live in
 * 'expo-file-system/legacy'. Some still type-check from the package root and only throw on a
 * device, which would leave a captured medical document on the phone (zero-retention rule).
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';

const USERS = ['src/api/download.ts', 'src/screens/camera/useScanUpload.ts'];

test('files that delete or download documents import the working file-system API', () => {
  for (const file of USERS) {
    const source = readFileSync(join(__dirname, '..', file), 'utf8');
    assert.match(source, /'expo-file-system\/legacy'/, file);
    assert.doesNotMatch(source, /(from |require\()'expo-file-system'/, file);
  }
});

test('the camera never enables barcode scanning, which on web fetches a reader from a CDN', () => {
  const source = readFileSync(join(__dirname, '..', 'src/screens/CameraScanScreen.tsx'), 'utf8');
  assert.doesNotMatch(source, /onBarcodeScanned/);
});
