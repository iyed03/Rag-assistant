import { Injectable } from '@angular/core';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface Conversation {
  id: string;
  title: string;
  messages: ChatMessage[];
  createdAt: string;
}

const STORAGE_KEY = 'rag-assistant-history';
const MAX_CONVERSATIONS = 50;

@Injectable({ providedIn: 'root' })
export class HistoryService {
  getConversations(): Conversation[] {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw) as Conversation[];
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  saveConversation(conv: Conversation): void {
    const list = this.getConversations();
    const idx = list.findIndex((c) => c.id === conv.id);
    if (idx >= 0) {
      list[idx] = conv;
    } else {
      list.unshift(conv);
    }
    if (list.length > MAX_CONVERSATIONS) list.length = MAX_CONVERSATIONS;
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
  }

  updateConversation(id: string, messages: ChatMessage[], title?: string): void {
    const list = this.getConversations();
    const conv = list.find((c) => c.id === id);
    if (conv) {
      conv.messages = messages;
      if (title) conv.title = title;
      conv.createdAt = new Date().toISOString();
      this.saveConversation(conv);
    } else {
      const newConv: Conversation = {
        id,
        title: title ?? this.makeTitle(messages),
        messages,
        createdAt: new Date().toISOString(),
      };
      this.saveConversation(newConv);
    }
  }

  createConversation(messages: ChatMessage[]): Conversation {
    const id = crypto.randomUUID();
    return {
      id,
      title: this.makeTitle(messages),
      messages: [...messages],
      createdAt: new Date().toISOString(),
    };
  }

  getConversation(id: string): Conversation | undefined {
    return this.getConversations().find((c) => c.id === id);
  }

  deleteConversation(id: string): void {
    const list = this.getConversations().filter((c) => c.id !== id);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
  }

  clearAll(): void {
    localStorage.removeItem(STORAGE_KEY);
  }

  private makeTitle(messages: ChatMessage[]): string {
    const firstUser = messages.find((m) => m.role === 'user');
    const text = firstUser?.content?.trim() ?? 'Nouvelle conversation';
    return text.length > 40 ? text.slice(0, 40) + '…' : text;
  }
}
