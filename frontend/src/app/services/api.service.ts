import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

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
