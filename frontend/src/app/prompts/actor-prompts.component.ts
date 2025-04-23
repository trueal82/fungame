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
    // TEST: Hardcoded actor to verify template rendering
    this.actors = [{name: 'Test', system_prompt: ['A']}];
    this.actorForms = [this.fb.group({
      name: ['Test'],
      image_url: [''],
      description: [''],
      system_prompt: this.fb.array(['A'].map((p: string) => this.fb.control(p)))
    })];
    // Comment out fetchActors for this test
    // this.fetchActors();
  }

  fetchActors() {
    this.loading = true;
    this.actorPromptService.getActorPrompts().subscribe(actors => {
      const safeActors = Array.isArray(actors) ? actors : [];
      this.actors = safeActors;
      console.log('Fetched actors:', this.actors); // Debug log
      this.actorForms = safeActors.map(actor => this.fb.group({
        name: [actor.name],
        image_url: [actor.image_url],
        description: [actor.description],
        system_prompt: this.fb.array((actor.system_prompt || []).map((p: string) => this.fb.control(p)))
      }));
      this.loading = false;
      this.cdr.markForCheck();
    }, error => {
      this.loading = false;
      this.error = 'Failed to load actor prompts.';
      this.cdr.markForCheck();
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
    const updatedActors = (Array.isArray(this.actors) ? this.actors : []).map((actor, idx) => ({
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
