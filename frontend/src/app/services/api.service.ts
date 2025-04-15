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

  sendText(payload: { actor: string; text: string; followingEventId?: string }): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}/event`, {
      type: "userInput",
      data: {
        actor: payload.actor,
        context: "User Interaction",
        action: payload.text
      },
      following_event_id: payload.followingEventId // Include following_event_id if provided
    });
  }

  sendGameEvent(actor: string, eventNumber: number, followingEventId?: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}/event`, {
      type: "gameEvent",
      data: {
        actor: actor,
        context: "Game Event Triggered",
        action: `Game Event ${eventNumber}`
      },
      following_event_id: followingEventId // Include following_event_id if provided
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
    return this.http.get<{ actors: any[] }>(`${this.baseUrl}/actor_prompt`).pipe(
      map(res => res.actors)
    );
  }

  saveActorPrompts(actors: any[]): Observable<any> {
    return this.http.post(`${this.baseUrl}/actor_prompt`, { actors });
  }
}
