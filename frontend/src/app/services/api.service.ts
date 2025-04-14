import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { map } from 'rxjs/operators';
import { environment } from '../../environments/environment';

interface Actor {
  name: string;
  imageUrl: string;
}

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getActors(): Observable<Actor[]> {
    return this.http.get<{actors: {name: string; image_url: string}[]}>(`${this.baseUrl}/actor`)
      .pipe(
        map(response => response.actors.map(actor => ({
          name: actor.name,
          imageUrl: actor.image_url // Map image_url to imageUrl
        })))
      );
  }

  sendText(payload: { actor: string; text: string }): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}/event`, {
      type: "userInput",
      data: {
        actor: payload.actor,
        context: "User Interaction", // Add a default context
        action: payload.text // Map text to action
      }
    });
  }

  sendGameEvent(actor: string, eventNumber: number): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}/event`, {
      type: "gameEvent",
      data: {
        actor: actor, // Use the selected actor
        context: "Game Event Triggered", // Add a default context
        action: `Game Event ${eventNumber}` // Describe the action
      }
    });
  }
}
