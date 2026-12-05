import { TestBed } from '@angular/core/testing';
import { of, throwError } from 'rxjs';
import { describe, it, expect, beforeEach, vi } from 'vitest';

import { Upload } from './upload';
import { Api } from '../../services/api';

describe('Upload component', () => {
  let component: Upload;

  const api = {
    uploadDocument: vi.fn()
  };

  beforeEach(() => {
    vi.resetAllMocks();

    TestBed.configureTestingModule({
      imports: [Upload],
      providers: [
        { provide: Api, useValue: api }
      ]
    });

    component = TestBed.createComponent(Upload).componentInstance;
  });

  it('should create the component', () => {
    expect(component).toBeTruthy();
  });

  it('should use scikit-learn by default', () => {
    expect(component.selectedModel).toBe('scikit-learn');
  });

  it('should offer four classification models', () => {
    expect(component.models.length).toBe(4);
  });

  it('should accept a valid file', () => {
    const file = new File(['Invoice'], 'invoice.txt');

    component.onFileSelected({
      target: { files: [file] }
    } as unknown as Event);

    expect(component.file()).toBe(file);
    expect(component.error()).toBe('');
  });

  it('should reject files larger than 5 MB', () => {
    const file = new File(
      [new Uint8Array(6 * 1024 * 1024)],
      'large.pdf'
    );

    component.onFileSelected({
      target: { files: [file] }
    } as unknown as Event);

    expect(component.file()).toBeNull();
    expect(component.error()).toContain('5 MB');
  });

  it('should not classify without a file', () => {
    component.classify();

    expect(api.uploadDocument).not.toHaveBeenCalled();
  });

  it('should classify a document successfully', () => {
    const file = new File(['Invoice'], 'invoice.txt');

    const result = {
      id: 1,
      category: 'invoice',
      confidence: 0.95
    };

    component.file.set(file);
    component.selectedModel = 'pytorch';

    api.uploadDocument.mockReturnValue(of(result));

    component.classify();

    expect(api.uploadDocument).toHaveBeenCalledWith(file, 'pytorch');
    expect(component.result()?.category).toBe('invoice');
    expect(component.loading()).toBe(false);
  });

  it('should handle classification errors', () => {
    component.file.set(new File(['Test'], 'test.txt'));

    api.uploadDocument.mockReturnValue(
      throwError(() => ({
        error: { detail: 'Processing failed' }
      }))
    );

    component.classify();

    expect(component.error()).toBe('Processing failed');
    expect(component.loading()).toBe(false);
    expect(component.result()).toBeNull();
  });
});
