import { Component, EventEmitter, Output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { CommonModule } from '@angular/common'; // Import CommonModule

@Component({
  selector: 'app-game-events',
  templateUrl: './game-events.component.html',
  styleUrls: ['./game-events.component.css'],
  imports: [MatButtonModule, MatCardModule, CommonModule], // Add CommonModule to imports
  standalone: true,
})
export class GameEventsComponent {
  @Output() sendGameEventEvent = new EventEmitter<number>();

  sendGameEvent(eventNumber: number) {
    this.sendGameEventEvent.emit(eventNumber);
  }
}
