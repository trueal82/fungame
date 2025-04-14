import { Component, ViewChild, AfterViewInit } from '@angular/core';
import { RouterModule } from '@angular/router';
import { LogViewComponent } from './log-view/log-view.component';
import { InteractionComponent } from './interaction/interaction.component';
import { GameEventsComponent } from './game-events/game-events.component';
import { MatCardModule } from '@angular/material/card';
import { ApiService } from './services/api.service';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css'],
  imports: [RouterModule, LogViewComponent, InteractionComponent, GameEventsComponent, MatCardModule],
  standalone: true,
})
export class AppComponent implements AfterViewInit {
  actors: any[] = [];
  selectedActor: string = '';
  selectedActorImageUrl: string = '';
  inputText: string = '';
  llmTextResponse: string = '';
  sentimentSmiley: string = '';
  logContent: string = '';

  @ViewChild('logTextArea', { static: false }) logTextArea: any;

  constructor(private apiService: ApiService) {
    this.refreshActors(); // Load actors only on initialization
  }

  ngAfterViewInit() {
    this.scrollToBottom();
  }

  refreshActors() {
    this.apiService.getActors().subscribe(data => {
      this.actors = data;
      if (data.length > 0 && !this.selectedActor) {
        this.selectedActor = data[0].name; // Only set the selected actor if none is already selected
        this.selectedActorImageUrl = this.actors.find(actor => actor.name === this.selectedActor)?.imageUrl || '';
      }
      this.log('Actors refreshed.');
    });
  }

  onActorChange(actorName: string) {
    const selectedActor = this.actors.find(actor => actor.name === actorName);
    if (selectedActor) {
      this.selectedActor = selectedActor.name;
      this.selectedActorImageUrl = selectedActor.imageUrl; // Use imageUrl directly
      this.log(`Selected actor: ${this.selectedActor}`);
    }
  }

  sendText(payload: { actor: string; text: string }) {
    if (!payload || !payload.actor || !payload.text) {
      this.log('Invalid payload received for sendText.');
      return;
    }

    // Log the request
    this.log(`Sending text: "${payload.text}" to actor: "${payload.actor}" with context: "User Interaction"`);

    this.apiService.sendText(payload).subscribe(response => {
      const llmResult = response.llm_result;

      // Map the backend response to frontend properties
      this.llmTextResponse = llmResult.llm_response.llm_text_response;
      this.sentimentSmiley = this.mapSentimentToEmoji(llmResult.llm_response.llm_sentiment);

      // Log the response
      this.log(`Received response: LLM Text Response: "${this.llmTextResponse}", Sentiment: "${this.sentimentSmiley}"`);
    });
  }

  private mapSentimentToEmoji(sentiment: string): string {
    switch (sentiment.toLowerCase()) {
      case 'positive':
        return '😊'; // Happy face for positive sentiment
      case 'neutral':
        return '😐'; // Neutral face for neutral sentiment
      case 'negative':
        return '😞'; // Sad face for negative sentiment
      default:
        return '❓'; // Question mark for unknown sentiment
    }
  }

  sendGameEvent(eventNumber: number) {
    if (!this.selectedActor) {
      this.log('No actor selected. Please select an actor before triggering a game event.');
      return;
    }

    this.apiService.sendGameEvent(this.selectedActor, eventNumber).subscribe(response => {
      const llmResult = response.llm_result;

      // Map the backend response to frontend properties
      this.llmTextResponse = llmResult.llm_response.llm_text_response;
      this.sentimentSmiley = this.mapSentimentToEmoji(llmResult.llm_response.llm_sentiment);

      // Log the interaction
      this.log(`Game Event ${eventNumber} sent for actor: "${this.selectedActor}".`);
      this.log(`Received response: LLM Text Response: "${this.llmTextResponse}", Sentiment: "${this.sentimentSmiley}"`);
    });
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
