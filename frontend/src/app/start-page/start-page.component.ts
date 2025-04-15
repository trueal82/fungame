import { Component, ViewChild, AfterViewInit } from '@angular/core';
import { ActorService } from '../services/actor.service';
import { ApiService } from '../services/api.service';
import { Actor } from '../models/actor.model';
import { InteractionComponent } from '../interaction/interaction.component';
import { GameEventsComponent } from '../game-events/game-events.component';
import { LogViewComponent } from '../log-view/log-view.component';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

@Component({
  selector: 'app-start-page',
  templateUrl: './start-page.component.html',
  styleUrls: ['./start-page.component.css'],
  imports: [
    InteractionComponent,
    GameEventsComponent,
    LogViewComponent,
    MatCardModule,
    MatButtonModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule
  ],
  standalone: true,
})
export class StartPageComponent implements AfterViewInit {
  actors: Actor[] = [];
  selectedActor: string = '';
  selectedActorImageUrl: string = '';
  inputText: string = '';
  llmTextResponse: string = '';
  sentimentSmiley: string = '';
  logContent: string = '';
  private lastEventId: string | null = null;

  @ViewChild('logTextArea', { static: false }) logTextArea: any;

  constructor(private actorService: ActorService, private apiService: ApiService) {
    this.refreshActors();
  }

  ngAfterViewInit() {
    this.scrollToBottom();
  }

  refreshActors() {
    this.actorService.getActors().subscribe(data => {
      this.actors = data;
      if (data.length > 0 && !this.selectedActor) {
        this.selectedActor = data[0].name;
        this.selectedActorImageUrl = this.actors.find(actor => actor.name === this.selectedActor)?.imageUrl || '';
      }
      this.log('Actors refreshed.');
    });
  }

  onActorChange(actorName: string) {
    const selectedActor = this.actors.find(actor => actor.name === actorName);
    if (selectedActor) {
      this.selectedActor = selectedActor.name;
      this.selectedActorImageUrl = selectedActor.imageUrl;
      this.log(`Selected actor: ${this.selectedActor}`);
    }
  }

  sendText(payload: { actor: string; text: string }) {
    if (!payload || !payload.actor || !payload.text) {
      this.log('Invalid payload received for sendText.');
      return;
    }
    this.log(`Sending text: "${payload.text}" to actor: "${payload.actor}" with context: "User Interaction"`);
    this.apiService.sendText({ 
      ...payload, 
      followingEventId: this.lastEventId || undefined
    }).subscribe(response => {
      const llmResult = response.llm_result;
      if (llmResult && llmResult.llm_response) {
        this.llmTextResponse = llmResult.llm_response.llm_text_response;
        this.sentimentSmiley = this.mapSentimentToEmoji(llmResult.llm_response.llm_sentiment);
      } else {
        this.log('Invalid LLM response received.');
      }
      this.lastEventId = response.event_id;
      this.log(`Received response: LLM Text Response: "${this.llmTextResponse}", Sentiment: "${this.sentimentSmiley}"`);
    });
  }

  sendGameEvent(eventNumber: number) {
    if (!this.selectedActor) {
      this.log('No actor selected. Please select an actor before triggering a game event.');
      return;
    }
    this.apiService.sendGameEvent(this.selectedActor, eventNumber, this.lastEventId || undefined).subscribe(response => {
      const llmResult = response.llm_result;
      if (llmResult && llmResult.llm_response) {
        this.llmTextResponse = llmResult.llm_response.llm_text_response;
        this.sentimentSmiley = this.mapSentimentToEmoji(llmResult.llm_response.llm_sentiment);
      } else {
        this.log('Invalid LLM response received.');
      }
      this.lastEventId = response.event_id;
      this.log(`Game Event ${eventNumber} sent for actor: "${this.selectedActor}".`);
      this.log(`Received response: LLM Text Response: "${this.llmTextResponse}", Sentiment: "${this.sentimentSmiley}"`);
    });
  }

  private mapSentimentToEmoji(sentiment: string | undefined): string {
    if (!sentiment) {
      return '\u2753';
    }
    switch (sentiment.toLowerCase()) {
      case 'positive':
        return '\ud83d\ude0a';
      case 'neutral':
        return '\ud83d\ude10';
      case 'negative':
        return '\ud83d\ude1e';
      default:
        return '\u2753';
    }
  }

  clearLog() {
    this.logContent = '';
  }

  log(message: string) {
    const separator = '****************************************';
    this.logContent += `${message}\n${separator}\n`;
    this.scrollToBottom();
  }

  scrollToBottom() {
    if (this.logTextArea && this.logTextArea.nativeElement) {
      this.logTextArea.nativeElement.scrollTop = this.logTextArea.nativeElement.scrollHeight;
    }
  }
}
