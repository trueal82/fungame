import { Component, ViewChild, AfterViewInit, ChangeDetectionStrategy, OnInit, ChangeDetectorRef } from '@angular/core';
import { ActorService } from '../services/actor.service';
import { ApiService } from '../services/api.service';
import { UtilityService } from '../services/utility.service';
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
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class StartPageComponent implements AfterViewInit, OnInit {
  actors: Actor[] = [];
  selectedActor: string = '';
  selectedActorImageUrl: string = '';
  inputText: string = '';
  llmTextResponse: string = '';
  sentimentSmiley: string = '';
  logContent: string = '';
  public lastEventId: string | null = null;

  @ViewChild('logTextArea', { static: false }) logTextArea: any;

  constructor(private actorService: ActorService, private apiService: ApiService, private utilityService: UtilityService, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    // Restore selectedActor and lastEventId from localStorage if available
    const storedActor = localStorage.getItem('selectedActor');
    const storedEventId = localStorage.getItem('eventId');
    if (storedActor) {
      this.selectedActor = storedActor;
    }
    if (storedEventId) {
      this.lastEventId = storedEventId;
    }
    this.actorService.getActors().subscribe(data => {
      this.actors = data;
      // Always ensure selectedActor is valid and never unselected
      if (!this.selectedActor || !this.actors.find(a => a.name === this.selectedActor)) {
        this.selectedActor = this.actors.length > 0 ? this.actors[0].name : '';
        this.selectedActorImageUrl = this.actors.length > 0 ? this.actors[0].imageUrl : '';
      } else {
        this.selectedActorImageUrl = this.actors.find(actor => actor.name === this.selectedActor)?.imageUrl || '';
      }
      this.cdr.detectChanges();
      this.log('Actors loaded (ngOnInit).');
    });
  }

  ngAfterViewInit() {
    this.scrollToBottom();
  }

  refreshActors() {
    this.actorService.getActors().subscribe(data => {
      this.actors = data;
      // Always ensure selectedActor is valid and never unselected
      if (!this.selectedActor || !this.actors.find(a => a.name === this.selectedActor)) {
        this.selectedActor = this.actors.length > 0 ? this.actors[0].name : '';
        this.selectedActorImageUrl = this.actors.length > 0 ? this.actors[0].imageUrl : '';
      } else {
        this.selectedActorImageUrl = this.actors.find(actor => actor.name === this.selectedActor)?.imageUrl || '';
      }
      // Force change detection to update child input bindings
      setTimeout(() => {}, 0);
      this.log('Actors refreshed.');
    });
  }

  onActorChange(actorName: string) {
    const selectedActor = this.actors.find(actor => actor.name === actorName);
    if (selectedActor) {
      this.selectedActor = selectedActor.name;
      this.selectedActorImageUrl = selectedActor.imageUrl;
      localStorage.setItem('selectedActor', this.selectedActor);
      this.log(`Selected actor: ${this.selectedActor}`);
    }
  }

  handleClearEventId() {
    this.lastEventId = '';
    localStorage.removeItem('eventId');
    this.cdr.detectChanges();
  }

  sendText(payload: { actor: string; text: string }) {
    if (!payload || !payload.actor || !payload.text) {
      this.log('Invalid payload received for sendText.');
      return;
    }
    // Only include followingEventId if lastEventId is not blank
    const followingEventId = this.lastEventId ? this.lastEventId : undefined;
    this.log(`Sending text: "${payload.text}" to actor: "${payload.actor}" with context: "User Interaction"`);
    this.apiService.sendText({ 
      ...payload, 
      followingEventId
    }).subscribe(response => {
      const llmResult = response.llm_result;
      if (llmResult && llmResult.llm_response) {
        this.llmTextResponse = llmResult.llm_response.llm_text_response;
        this.sentimentSmiley = this.utilityService.mapSentimentToEmoji(llmResult.llm_response.llm_sentiment);
      } else {
        this.log('Invalid LLM response received.');
      }
      this.lastEventId = response.event_id;
      localStorage.setItem('eventId', this.lastEventId || '');
      this.log(`Received response: LLM Text Response: "${this.llmTextResponse}", Sentiment: "${this.sentimentSmiley}"`);
    });
  }

  sendGameEvent(eventNumber: number) {
    if (!this.selectedActor) {
      this.log('No actor selected. Please select an actor before triggering a game event.');
      return;
    }
    // Only include followingEventId if lastEventId is not blank
    const followingEventId = this.lastEventId ? this.lastEventId : undefined;
    this.apiService.sendGameEvent(this.selectedActor, eventNumber, followingEventId).subscribe(response => {
      const llmResult = response.llm_result;
      if (llmResult && llmResult.llm_response) {
        this.llmTextResponse = llmResult.llm_response.llm_text_response;
        this.sentimentSmiley = this.utilityService.mapSentimentToEmoji(llmResult.llm_response.llm_sentiment);
        this.cdr.detectChanges(); // Force UI update for OnPush
      } else {
        this.log('Invalid LLM response received.');
      }
      this.lastEventId = response.event_id;
      localStorage.setItem('eventId', this.lastEventId || '');
      this.log(`Game Event ${eventNumber} sent for actor: "${this.selectedActor}".`);
      this.log(`Received response: LLM Text Response: "${this.llmTextResponse}", Sentiment: "${this.sentimentSmiley}"`);
    });
  }

  private mapSentimentToEmoji(sentiment: string | undefined): string {
    // Deprecated: Use UtilityService instead
    return this.utilityService.mapSentimentToEmoji(sentiment);
  }

  clearLog() {
    this.logContent = '';
  }

  log(message: string) {
    this.logContent = this.utilityService.appendLog(this.logContent, message);
    this.cdr.detectChanges(); // Force UI update for log changes
    this.scrollToBottom();
  }

  scrollToBottom() {
    if (this.logTextArea && this.logTextArea.nativeElement) {
      this.logTextArea.nativeElement.scrollTop = this.logTextArea.nativeElement.scrollHeight;
    }
  }
}
