import { environment } from '../../../environments/environment';
import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { Api } from '../../services/api';
import { DocumentResult } from '../../interfaces/document';

@Component({
  selector: 'app-upload',
  imports: [
    CommonModule,
    FormsModule,
    MatButtonModule,
    MatIconModule,
    MatFormFieldModule,
    MatSelectModule,
    MatProgressSpinnerModule
  ],
  templateUrl: './upload.html',
  styleUrl: './upload.scss'
})
export class Upload {

  private api = inject(Api);

  file = signal<File | null>(null);
  result = signal<DocumentResult | null>(null);
  loading = signal(false);
  error = signal('');

  demoMode = environment.demoMode;

  inputMode: 'upload' | 'sample' = 'upload';

  changeMode(mode: 'upload' | 'sample') {
    this.inputMode = mode;
    this.file.set(null);
    this.result.set(null);
    this.error.set('');
  }

  selectedSample = 'invoice.pdf';

  samples = [
    'invoice.pdf',
    'receipt.png',
    'scanned_receipt.pdf',
    'contract.txt'
  ];

  selectedModel = 'scikit-learn';

  models = [
    { id: 'scikit-learn', name: 'TF-IDF + Logistic Regression' },
    { id: 'optimized', name: 'Optimized Logistic Regression' },
    { id: 'pytorch', name: 'PyTorch Neural Network' },
    { id: 'transformer', name: 'DistilBERT + LoRA' }
  ].filter(model =>
    !this.demoMode ||
    ['scikit-learn', 'optimized'].includes(model.id)
  );

  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];

    this.error.set('');
    this.result.set(null);
    this.file.set(null);

    if (!file) return;

    if (file.size > 5 * 1024 * 1024) {
      this.error.set('Maximum file size is 5 MB.');
      return;
    }

    this.file.set(file);
  }

  classify() {
    const file = this.file();

    const useSample = this.demoMode && this.inputMode === 'sample';

    if ((!file && !useSample) || this.loading()) return;

    this.loading.set(true);
    this.error.set('');
    this.result.set(null);

    const request = useSample
      ? this.api.classifySample(
          this.selectedSample,
          this.selectedModel
        )
      : this.api.uploadDocument(file!, this.selectedModel);

    request.subscribe({
      next: result => {
        this.result.set(result);
        this.loading.set(false);
      },
      error: err => {
        this.error.set(
          typeof err.error?.detail === 'string'
            ? err.error.detail
            : 'Document processing failed.'
        );
        this.loading.set(false);
      }
    });
  }
}
