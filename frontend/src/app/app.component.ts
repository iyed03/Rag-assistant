import { Component, ViewChild, ElementRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RagService, type UploadResponse, type ChatResponse } from './services/rag.service';
import { HistoryService, type Conversation, type ChatMessage } from './services/history.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.scss',
})
export class AppComponent {
  @ViewChild('messagesEl') messagesEl!: ElementRef<HTMLElement>;

  // Upload state
  file: File | null = null;
  isDragging = false;
  isUploading = false;
  uploadResult: { success: boolean; message: string } | null = null;

  // Chat state
  question = '';
  isAsking = false;
  messages: ChatMessage[] = [];
  currentConversationId: string | null = null;

  // History
  historyOpen = false;
  conversations: Conversation[] = [];

  constructor(
    private rag: RagService,
    private history: HistoryService,
  ) {
    this.loadHistory();
  }

  private loadHistory(): void {
    this.conversations = this.history.getConversations();
    const last = this.conversations[0];
    if (last) {
      this.currentConversationId = last.id;
      this.messages = [...last.messages];
    }
  }

  private saveCurrent(): void {
    if (this.messages.length === 0) return;
    if (this.currentConversationId) {
      this.history.updateConversation(
        this.currentConversationId,
        this.messages,
      );
    } else {
      const conv = this.history.createConversation(this.messages);
      this.currentConversationId = conv.id;
      this.history.saveConversation(conv);
    }
    this.conversations = this.history.getConversations();
  }

  newConversation(): void {
    this.saveCurrent();
    this.currentConversationId = null;
    this.messages = [];
    this.historyOpen = false;
  }

  loadConversation(conv: Conversation): void {
    this.saveCurrent();
    this.currentConversationId = conv.id;
    this.messages = [...conv.messages];
    this.historyOpen = false;
  }

  deleteConversation(e: Event, id: string): void {
    e.stopPropagation();
    this.history.deleteConversation(id);
    if (this.currentConversationId === id) {
      this.currentConversationId = null;
      this.messages = [];
    }
    this.conversations = this.history.getConversations();
  }

  toggleHistory(): void {
    this.historyOpen = !this.historyOpen;
    if (this.historyOpen) this.conversations = this.history.getConversations();
  }

  formatDate(iso: string): string {
    const d = new Date(iso);
    const now = new Date();
    const sameDay = d.toDateString() === now.toDateString();
    if (sameDay) return d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
    return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' });
  }

  // --- Upload handlers ---
  onDragOver(e: DragEvent): void {
    e.preventDefault();
    e.stopPropagation();
    this.isDragging = true;
  }

  onDragLeave(e: DragEvent): void {
    e.preventDefault();
    e.stopPropagation();
    this.isDragging = false;
  }

  onDrop(e: DragEvent): void {
    e.preventDefault();
    e.stopPropagation();
    this.isDragging = false;
    const files = e.dataTransfer?.files;
    if (files?.length) this.handleFile(files[0]);
  }

  onFileSelect(e: Event): void {
    const input = e.target as HTMLInputElement;
    const file = input.files?.[0];
    if (file) this.handleFile(file);
    input.value = '';
  }

  private handleFile(file: File): void {
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (ext !== 'pdf' && ext !== 'txt') {
      this.uploadResult = { success: false, message: 'Format accepté : PDF ou TXT uniquement.' };
      return;
    }
    this.file = file;
    this.uploadResult = null;
    this.doUpload();
  }

  doUpload(): void {
    if (!this.file) return;
    this.isUploading = true;
    this.uploadResult = null;
    this.rag.uploadDocument(this.file).subscribe((res) => {
      this.isUploading = false;
      if ('error' in res) {
        this.uploadResult = { success: false, message: res.error };
      } else {
        const r = res as UploadResponse;
        this.uploadResult = {
          success: true,
          message: `${r.filename} indexé (${r.chunks_indexed} bloc(s)).`,
        };
        this.file = null;
      }
    });
  }

  clearUploadResult(): void {
    this.uploadResult = null;
  }

  // --- Chat handlers ---
  sendQuestion(): void {
    const q = this.question.trim();
    if (!q || this.isAsking) return;
    this.question = '';
    this.messages.push({ role: 'user', content: q });
    if (!this.currentConversationId) {
      const conv = this.history.createConversation(this.messages);
      this.currentConversationId = conv.id;
      this.history.saveConversation(conv);
      this.conversations = this.history.getConversations();
    }
    this.isAsking = true;
    this.rag.askQuestion(q).subscribe((res) => {
      this.isAsking = false;
      if ('error' in res) {
        this.messages.push({ role: 'assistant', content: `Erreur : ${res.error}` });
      } else {
        const r = res as ChatResponse;
        this.messages.push({ role: 'assistant', content: r.answer });
      }
      this.saveCurrent();
      setTimeout(() => this.scrollToBottom(), 50);
    });
    setTimeout(() => this.scrollToBottom(), 50);
  }

  private scrollToBottom(): void {
    const el = this.messagesEl?.nativeElement;
    if (el) el.scrollTop = el.scrollHeight;
  }
}
