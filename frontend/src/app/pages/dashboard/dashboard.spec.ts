import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';
import { describe, it, expect, beforeEach, vi } from 'vitest';

import { Dashboard } from './dashboard';
import { Api } from '../../services/api';

describe('Dashboard', () => {
  const stats = {
    total_documents: 4,
    average_confidence: 0.91,
    available_models: 4,
    categories: {
      invoice: 1,
      receipt: 2,
      contract: 1
    }
  };

  const models = [
    { id: 'scikit-learn', f1_score: 0.5294 },
    { id: 'transformer', f1_score: 0.7245 }
  ];

  const api = {
    getStats: vi.fn(),
    getDocuments: vi.fn(),
    getModels: vi.fn()
  };

  beforeEach(() => {
    vi.resetAllMocks();

    api.getStats.mockReturnValue(of(stats));
    api.getDocuments.mockReturnValue(of([]));
    api.getModels.mockReturnValue(of(models));

    TestBed.configureTestingModule({
      imports: [Dashboard],
      providers: [
        provideRouter([]),
        { provide: Api, useValue: api }
      ]
    });
  });

  function createDashboard() {
    const fixture = TestBed.createComponent(Dashboard);
    const component = fixture.componentInstance;

    vi.spyOn(component as any, 'renderCharts')
      .mockImplementation(() => {});

    fixture.detectChanges();

    return component;
  }

  it('should create', () => {
    expect(createDashboard()).toBeTruthy();
  });

  it('should load dashboard statistics', () => {
    const component = createDashboard();

    expect(component.stats()).toEqual(stats);
    expect(component.loading()).toBe(false);
  });

  it('should load model metrics', () => {
    const component = createDashboard();

    expect(component.models().length).toBe(2);
  });

  it('should handle backend errors', () => {
    api.getStats.mockReturnValue(
      throwError(() => new Error('Network error'))
    );

    const component = createDashboard();

    expect(component.error()).not.toBe('');
    expect(component.loading()).toBe(false);
  });
});
