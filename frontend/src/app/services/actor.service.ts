import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { map } from 'rxjs/operators';
import { environment } from '../../environments/environment';
import { Actor } from '../models/actor.model';

@Injectable({
  providedIn: 'root'
})
export class ActorService {
  private baseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getActors(): Observable<Actor[]> {
    return this.http.get<{ actors: { name: string; image_url: string }[] } | { name: string; image_url: string }[]>(`${this.baseUrl}/actor`)
      .pipe(
        map(response => {
          // Normalize: handle both { actors: [...] } and [...]
          const actorsArray = Array.isArray(response)
            ? response
            : (Array.isArray(response.actors) ? response.actors : []);
          return actorsArray.map(actor => ({
            ...actor,
            imageUrl: actor.image_url // Optionally map snake_case to camelCase
          }));
        })
      );
  }
}
