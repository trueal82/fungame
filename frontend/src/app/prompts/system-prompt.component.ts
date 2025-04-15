import { Component } from '@angular/core';
import { SystemPromptEditorComponent } from './system-prompt-editor/system-prompt-editor.component';

@Component({
  selector: 'app-system-prompt',
  templateUrl: './system-prompt.component.html',
  styleUrls: ['./system-prompt.component.css'],
  imports: [SystemPromptEditorComponent],
  standalone: true,
})
export class SystemPromptComponent {}