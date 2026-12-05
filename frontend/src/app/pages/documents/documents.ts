import {
  Component,
  inject,
  signal,
  computed,
  OnInit
} from '@angular/core';

import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';

import { Api } from '../../services/api';
import { DocumentResult } from '../../interfaces/document';

@Component({
  selector: 'app-documents',
  imports: [
    CommonModule,
    RouterLink,
    MatButtonModule,
    MatIconModule
  ],
  templateUrl: './documents.html',
  styleUrl: './documents.scss'
})
export class Documents implements OnInit {

  private api = inject(Api);

  documents = signal<DocumentResult[]>([]);
  selected = signal<DocumentResult | null>(null);
  search = signal('');
  error = signal('');
  loading = signal(true);
  deleting = signal<number | null>(null);

  filteredDocuments = computed(() => {
    const query = this.search().toLowerCase().trim();

    return this.documents().filter(document =>
      document.filename.toLowerCase().includes(query) ||
      document.category.toLowerCase().includes(query) ||
      document.model.toLowerCase().includes(query)
    );
  });

  ngOnInit() {
    this.api.getDocuments().subscribe({
      next: documents => {
        this.documents.set(documents);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Unable to load documents.');
        this.loading.set(false);
      }
    });
  }

  view(document: DocumentResult) {
    this.selected.set(document);
  }

  remove(document: DocumentResult) {
    if (this.deleting() !== null) return;

    if (!window.confirm(`Delete ${document.filename}?`)) return;

    this.deleting.set(document.id);
    this.error.set('');

    this.api.deleteDocument(document.id).subscribe({
      next: () => {
        this.documents.update(documents =>
          documents.filter(d => d.id !== document.id)
        );

        if (this.selected()?.id === document.id) {
          this.selected.set(null);
        }

        this.deleting.set(null);
      },
      error: () => {
        this.error.set('Unable to delete document.');
        this.deleting.set(null);
      }
    });
  }
}
