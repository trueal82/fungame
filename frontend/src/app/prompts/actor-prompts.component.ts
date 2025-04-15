import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { FormBuilder, FormArray, FormControl, FormGroup, ReactiveFormsModule } from '@angular/forms';
import { MatTabsModule } from '@angular/material/tabs';
import { MatButtonModule } from '@angular/material/button';
import { MatInputModule } from '@angular/material/input';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { CommonModule } from '@angular/common';
import { ActorPromptService } from '../services/api.service';

@Component({
  selector: 'app-actor-prompts',
  templateUrl: './actor-prompts.component.html',
  styleUrls: ['./actor-prompts.component.css'],
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, MatTabsModule, MatButtonModule, MatInputModule, MatIconModule, MatTableModule]
})
export class ActorPromptsComponent implements OnInit {
  actors: any[] = [];
  actorForms: FormGroup[] = [];
  loading = false;
  error = '';
  success = '';
  selectedTabIndex = 0;

  constructor(private actorPromptService: ActorPromptService, private fb: FormBuilder, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    this.fetchActors();
  }

  fetchActors() {
    this.loading = true;
    this.actorPromptService.getActorPrompts().subscribe({
      next: (actors) => {
        this.actors = actors;
        this.actorForms = actors.map(actor => this.fb.group({
          system_prompt: this.fb.array(actor.system_prompt.map((p: string) => new FormControl(p)))
        }));
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: () => {
        this.error = 'Failed to load actors.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }

  getSystemPromptArray(idx: number): FormArray {
    return this.actorForms[idx].get('system_prompt') as FormArray;
  }

  addPrompt(idx: number) {
    const arr = this.getSystemPromptArray(idx);
    arr.push(new FormControl(''));
    // Force table update by resetting the array reference
    (arr as any).controls = [...arr.controls];
    this.cdr.markForCheck();
  }

  removePrompt(idx: number, promptIdx: number) {
    const arr = this.getSystemPromptArray(idx);
    arr.removeAt(promptIdx);
    // Force table update by resetting the array reference
    (arr as any).controls = [...arr.controls];
    this.cdr.markForCheck();
  }

  saveActorPrompts() {
    this.loading = true;
    this.error = '';
    this.success = '';
    // Update the actors array with the edited prompts
    const updatedActors = this.actors.map((actor, idx) => ({
      ...actor,
      system_prompt: this.getSystemPromptArray(idx).value
    }));
    this.actorPromptService.saveActorPrompts(updatedActors).subscribe({
      next: () => {
        this.success = 'Actor prompts saved!';
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: () => {
        this.error = 'Failed to save actor prompts.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }
}
