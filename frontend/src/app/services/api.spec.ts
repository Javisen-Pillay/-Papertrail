import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import {
  HttpTestingController,
  provideHttpClientTesting
} from '@angular/common/http/testing';
import { describe, it, expect, beforeEach, afterEach } from 'vitest';

import { Api } from './api';

describe('Api service', () => {
  let service: Api;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting()
      ]
    });

    service = TestBed.inject(Api);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
  });

  it('should create the service', () => {
    expect(service).toBeTruthy();
  });

  it('should check backend health', () => {
    service.health().subscribe(result => {
      expect(result.status).toBe('healthy');
    });

    const request = http.expectOne('/health');
    expect(request.request.method).toBe('GET');

    request.flush({ status: 'healthy' });
  });

  it('should retrieve dashboard statistics', () => {
    const stats = {
      total_documents: 4,
      average_confidence: 0.91,
      available_models: 4,
      categories: { invoice: 2, receipt: 2 }
    };

    service.getStats().subscribe(result => {
      expect(result).toEqual(stats);
    });

    const request = http.expectOne('/api/stats');
    expect(request.request.method).toBe('GET');

    request.flush(stats);
  });

  it('should retrieve documents', () => {
    service.getDocuments().subscribe(result => {
      expect(result).toEqual([]);
    });

    const request = http.expectOne('/api/documents');
    expect(request.request.method).toBe('GET');

    request.flush([]);
  });

  it('should retrieve an individual document', () => {
    service.getDocument(1).subscribe(result => {
      expect(result.id).toBe(1);
    });

    const request = http.expectOne('/api/documents/1');
    expect(request.request.method).toBe('GET');

    request.flush({ id: 1 });
  });

  it('should retrieve model metrics', () => {
    service.getModels().subscribe(result => {
      expect(result.length).toBe(1);
    });

    const request = http.expectOne('/api/models');
    expect(request.request.method).toBe('GET');

    request.flush([{ id: 'pytorch', accuracy: 0.95 }]);
  });

  it('should upload a document with the selected model', () => {
    const file = new File(
      ['Invoice sample'],
      'invoice.txt',
      { type: 'text/plain' }
    );

    service.uploadDocument(file, 'pytorch').subscribe();

    const request = http.expectOne('/api/documents');

    expect(request.request.method).toBe('POST');
    expect(request.request.body instanceof FormData).toBe(true);
    expect(request.request.body.get('model')).toBe('pytorch');
    expect(request.request.body.get('file').name).toBe('invoice.txt');

    request.flush({ id: 1, category: 'invoice' });
  });

  it('should delete a document', () => {
    service.deleteDocument(1).subscribe();

    const request = http.expectOne('/api/documents/1');
    expect(request.request.method).toBe('DELETE');

    request.flush({ message: 'Document deleted' });
  });

  it('should propagate API errors', () => {
    service.getStats().subscribe({
      next: () => {
        throw new Error('Expected request to fail');
      },
      error: error => {
        expect(error.status).toBe(500);
      }
    });

    const request = http.expectOne('/api/stats');

    request.flush(
      { detail: 'Server error' },
      { status: 500, statusText: 'Server Error' }
    );
  });
});
