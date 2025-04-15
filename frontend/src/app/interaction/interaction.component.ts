import { Component, EventEmitter, Input, Output } from '@angular/core';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { FormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button'; // Corrected import
import { CommonModule } from '@angular/common'; // Import CommonModule

@Component({
  selector: 'app-interaction',
  templateUrl: './interaction.component.html',
  styleUrls: ['./interaction.component.css'],
  imports: [MatFormFieldModule, MatInputModule, MatSelectModule, FormsModule, MatCardModule, MatButtonModule, CommonModule], // Add CommonModule to imports
  standalone: true,
})
export class InteractionComponent {
  @Input() actors: any[] = [];
  @Input() selectedActor: string = '';
  @Input() selectedActorImageUrl: string = '';
  @Input() inputText: string = '';
  @Input() llmTextResponse: string = '';
  @Input() sentimentSmiley: string = '';
  @Input() eventId: string = '';

  @Output() refreshActorsEvent = new EventEmitter<void>();
  @Output() actorChangeEvent = new EventEmitter<string>();
  @Output() sendTextEvent = new EventEmitter<{ actor: string; text: string }>();
  @Output() logEvent = new EventEmitter<string>(); // Emit log messages
  @Output() clearEventId = new EventEmitter<void>();

  refreshActors() {
    this.refreshActorsEvent.emit();
  }

  onActorChange(actorName: string) {
    this.actorChangeEvent.emit(actorName); // Emit the selected actor's name
  }

  sendText() {
    if (!this.inputText.trim()) {
      this.logEvent.emit('Input text is empty. Please enter some text.');
      return;
    }

    const payload = { actor: this.selectedActor, text: this.inputText };
    this.sendTextEvent.emit(payload); // Emit the correct payload

    // Log the interaction
    this.logEvent.emit(`Sent text: "${this.inputText}" to actor: "${this.selectedActor}"`);

    // Clear the input field
    this.inputText = '';
  }
}
