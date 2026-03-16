import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, catchError, of } from 'rxjs';
import { environment } from '../../environments/environment';

export interface UploadResponse {
  document_id: string;
  filename: string;
  chunks_indexed: number;
  status: string;
}

export interface ChatResponse {
  question: string;
  answer: string;
}

@Injectable({ providedIn: 'root' })
export class RagService {
  private readonly apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  uploadDocument(file: File): Observable<UploadResponse | { error: string }> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http
      .post<UploadResponse>(`${this.apiUrl}/api/documents/upload`, formData)
      .pipe(
        catchError((err) => {
          const msg = err.error?.detail || err.message || 'Erreur lors de l\'upload';
          return of({ error: typeof msg === 'string' ? msg : JSON.stringify(msg) });
        })
      );
  }

  askQuestion(question: string): Observable<ChatResponse | { error: string }> {
    const params = { question };
    return this.http
      .get<ChatResponse>(`${this.apiUrl}/api/chat/ask`, { params })
      .pipe(
        catchError((err) => {
          const msg = err.error?.detail || err.message || 'Erreur lors de la requête';
          return of({ error: typeof msg === 'string' ? msg : JSON.stringify(msg) });
        })
      );
  }
}
