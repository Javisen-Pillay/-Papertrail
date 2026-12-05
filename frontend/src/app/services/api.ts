import { environment } from '../../environments/environment';
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import {
  DocumentResult,
  ModelMetrics,
  DashboardStats
} from '../interfaces/document';

@Injectable({
  providedIn: 'root'
})
export class Api {

  private http = inject(HttpClient);
  private baseUrl = `${environment.apiUrl}/api`;

  getStats(): Observable<DashboardStats> {
    return this.http.get<DashboardStats>(
      `${this.baseUrl}/stats`
    );
  }

  getDocuments(): Observable<DocumentResult[]> {
    return this.http.get<DocumentResult[]>(
      `${this.baseUrl}/documents`
    );
  }

  getDocument(id: number): Observable<DocumentResult> {
    return this.http.get<DocumentResult>(
      `${this.baseUrl}/documents/${id}`
    );
  }

  getModels(): Observable<ModelMetrics[]> {
    return this.http.get<ModelMetrics[]>(
      `${this.baseUrl}/models`
    );
  }

  uploadDocument(
    file: File,
    model: string
  ): Observable<DocumentResult> {

    const formData = new FormData();

    formData.append('file', file);
    formData.append('model', model);

    return this.http.post<DocumentResult>(
      `${this.baseUrl}/documents`,
      formData
    );
  }

  classifySample(
    sample: string,
    model: string
  ): Observable<DocumentResult> {
    return this.http.post<DocumentResult>(
      `${this.baseUrl}/demo/classify`,
      null,
      { params: { sample, model } }
    );
  }

  deleteDocument(id: number) {
    return this.http.delete(
      `${this.baseUrl}/documents/${id}`
    );
  }

  health() {
    return this.http.get<{ status: string }>(`${environment.apiUrl}/health`);
  }
}
