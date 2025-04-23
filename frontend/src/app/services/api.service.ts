import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { map } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  sendText(payload: { actor: string; text: string; eventId?: string }): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}/event`, {
      type: "userInput",
      data: {
        actor: payload.actor,
        context: "User Interaction",
        action: payload.text
      },
      event_id: payload.eventId // Use event_id instead of following_event_id
    });
  }

  sendGameEvent(actor: string, eventNumber: number, eventId?: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}/event`, {
      type: "gameEvent",
      data: {
        actor: actor,
        context: "Game Event Triggered",
        action: `Game Event ${eventNumber}`
      },
      event_id: eventId // Use event_id instead of following_event_id
    });
  }
}

@Injectable({ providedIn: 'root' })
export class SystemPromptService {
  private baseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getPrompts(): Observable<string[]> {
    return this.http.get<{ prompts: string[] }>(`${this.baseUrl}/system_prompt`).pipe(
      map(res => res.prompts)
    );
  }

  savePrompts(prompts: string[]): Observable<any> {
    return this.http.post(`${this.baseUrl}/system_prompt`, { prompts });
  }
}

@Injectable({ providedIn: 'root' })
export class ActorPromptService {
  private baseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getActorPrompts(): Observable<any[]> {
    return this.http.get<any[]>(`${this.baseUrl}/actor_prompt`).pipe(
      map(res => {
        if (Array.isArray(res)) {
          return res;
        }
        if (res && typeof res === 'object' && Array.isArray(res.actors)) {
          return res.actors;
        }
        return [];
      })
    );
  }

  saveActorPrompts(actors: any[]): Observable<any> {
    return this.http.post(`${this.baseUrl}/actor_prompt`, { actors });
  }
}
