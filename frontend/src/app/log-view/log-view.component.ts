import { Component, Input, Output, EventEmitter } from '@angular/core';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button'; // Corrected import
import { MatCardModule } from '@angular/material/card';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-log-view',
  templateUrl: './log-view.component.html',
  styleUrls: ['./log-view.component.css'],
  imports: [MatInputModule, MatButtonModule, MatCardModule, FormsModule],
  standalone: true,
})
export class LogViewComponent {
  @Input() logContent: string = '';
  @Output() clearLogEvent = new EventEmitter<void>();

  clearLog() {
    this.clearLogEvent.emit();
  }
}
