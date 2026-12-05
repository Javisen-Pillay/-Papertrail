import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';
import {
  describe, it, expect, beforeEach, afterEach, vi
} from 'vitest';

import { Documents } from './documents';
import { Api } from '../../services/api';
import { DocumentResult } from '../../interfaces/document';

describe('Documents component', () => {
  let component: Documents;

  const sample: DocumentResult = {
    id: 1,
    filename: 'invoice.pdf',
    category: 'invoice',
    confidence: 0.95,
    extracted_text: 'Sample invoice',
    word_count: 2,
    model: 'scikit-learn',
    probabilities: { invoice: 0.95 },
    processing_time_seconds: 0.2,
    created_at: '2026-12-04T12:00:00'
  };

  const documents = [
    sample,
    {
      ...sample,
      id: 2,
      filename: 'receipt.png',
      category: 'receipt',
      model: 'pytorch'
    }
  ];

  const api = {
    getDocuments: vi.fn(),
    deleteDocument: vi.fn()
  };

  beforeEach(() => {
    vi.resetAllMocks();

    api.getDocuments.mockReturnValue(of(documents));
    api.deleteDocument.mockReturnValue(of({}));

    TestBed.configureTestingModule({
      imports: [Documents],
      providers: [
        provideRouter([]),
        { provide: Api, useValue: api }
      ]
    });

    component = TestBed.createComponent(Documents).componentInstance;
    component.ngOnInit();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('should create the component', () => {
    expect(component).toBeTruthy();
  });

  it('should load documents', () => {
    expect(component.documents().length).toBe(2);
    expect(component.loading()).toBe(false);
  });

  it('should search by filename', () => {
    component.search.set('invoice.pdf');

    expect(component.filteredDocuments().length).toBe(1);
  });

  it('should search by category', () => {
    component.search.set('receipt');

    expect(component.filteredDocuments()[0].id).toBe(2);
  });

  it('should search by model', () => {
    component.search.set('pytorch');

    expect(component.filteredDocuments().length).toBe(1);
  });

  it('should support case-insensitive search', () => {
    component.search.set('INVOICE');

    expect(component.filteredDocuments().length).toBe(1);
  });

  it('should return no results for unmatched search', () => {
    component.search.set('unknown');

    expect(component.filteredDocuments().length).toBe(0);
  });

  it('should display document details', () => {
    component.view(sample);

    expect(component.selected()).toEqual(sample);
  });

  it('should delete a document after confirmation', () => {
    vi.spyOn(window, 'confirm').mockReturnValue(true);

    component.remove(sample);

    expect(api.deleteDocument).toHaveBeenCalledWith(1);
    expect(component.documents().length).toBe(1);
  });

  it('should not delete when confirmation is cancelled', () => {
    vi.spyOn(window, 'confirm').mockReturnValue(false);

    component.remove(sample);

    expect(api.deleteDocument).not.toHaveBeenCalled();
    expect(component.documents().length).toBe(2);
  });

  it('should handle loading errors', () => {
    api.getDocuments.mockReturnValue(
      throwError(() => new Error('Network error'))
    );

    component.ngOnInit();

    expect(component.error()).toBe('Unable to load documents.');
    expect(component.loading()).toBe(false);
  });
});
