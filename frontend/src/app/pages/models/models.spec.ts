import { TestBed } from '@angular/core/testing';
import { describe, it, expect, beforeEach } from 'vitest';

import { Models } from './models';
import { Api } from '../../services/api';
import { ModelMetrics } from '../../interfaces/document';

describe('Models component', () => {
  let component: Models;

  const baseline: ModelMetrics = {
    id: 'scikit-learn',
    model: 'Logistic Regression',
    evaluation_split: 'validation',
    accuracy: 0.68,
    precision: 0.49,
    recall: 0.60,
    f1_score: 0.53,
    training_time_seconds: 0.1
  };

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [Models],
      providers: [
        { provide: Api, useValue: {} }
      ]
    });

    component = TestBed.createComponent(Models).componentInstance;
  });

  it('should create the component', () => {
    expect(component).toBeTruthy();
  });

  it('should handle an empty model list', () => {
    expect(component.bestModel()).toBeUndefined();
  });

  it('should identify the model with the highest F1 score', () => {
    component.models.set([
      baseline,
      {
        ...baseline,
        id: 'transformer',
        model: 'DistilBERT + LoRA',
        f1_score: 0.7245
      },
      {
        ...baseline,
        id: 'pytorch',
        f1_score: 0.4211
      }
    ]);

    expect(component.bestModel()?.id).toBe('transformer');
  });

  it('should preserve the original model order', () => {
    component.models.set([
      baseline,
      {
        ...baseline,
        id: 'transformer',
        f1_score: 0.7245
      }
    ]);

    component.bestModel();

    expect(component.models()[0].id).toBe('scikit-learn');
  });
});
