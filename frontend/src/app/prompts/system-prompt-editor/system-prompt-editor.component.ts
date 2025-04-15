import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormBuilder, FormArray, FormControl, ReactiveFormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatInputModule } from '@angular/material/input';
import { MatTableModule } from '@angular/material/table';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { CommonModule } from '@angular/common';
import { environment } from '../../../environments/environment';
import { SystemPromptService } from '../../services/api.service';

interface PromptRow {
  text: FormControl<string | null>;
  isNew: boolean;
}

@Component({
  selector: 'app-system-prompt-editor',
  templateUrl: './system-prompt-editor.component.html',
  styleUrls: ['./system-prompt-editor.component.css'],
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, MatButtonModule, MatInputModule, MatTableModule, MatIconModule, MatProgressSpinnerModule]
})
export class SystemPromptEditorComponent implements OnInit {
  promptsForm;
  loading = false;
  error = '';
  success = '';
  displayedColumns: string[] = ['prompt', 'actions'];
  dataSource: PromptRow[] = [];

  constructor(private systemPromptService: SystemPromptService, private fb: FormBuilder, private cdr: ChangeDetectorRef) {
    this.promptsForm = this.fb.group({
      prompts: this.fb.array([])
    });
  }

  ngOnInit() {
    this.fetchPrompts();
  }

  get prompts() {
    return this.promptsForm.get('prompts') as FormArray;
  }

  fetchPrompts() {
    this.loading = true;
    this.systemPromptService.getPrompts().subscribe({
      next: (prompts) => {
        this.prompts.clear();
        this.dataSource = [];
        
        // Add existing prompts
        prompts.forEach(p => {
          const control = new FormControl(p);
          this.prompts.push(control);
          this.dataSource.push({ text: control, isNew: false });
        });
        
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: (err) => {
        this.error = 'Failed to load prompts.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }

  addPrompt() {
    console.log('Adding new prompt');
    const control = new FormControl('') as FormControl<string | null>;
    this.prompts.push(control);
    this.dataSource = [...this.dataSource, { text: control, isNew: true }];
    console.log('Prompts count:', this.prompts.length);
    console.log('DataSource:', this.dataSource);
  }

  removePrompt(i: number) {
    this.prompts.removeAt(i);
    this.dataSource.splice(i, 1);
    this.dataSource = [...this.dataSource]; // trigger table update
    this.cdr.markForCheck(); // ensure UI updates
  }

  confirmNewPrompt(i: number) {
    console.log('Confirming new prompt at index:', i);
    
    if (this.dataSource[i]) {
      // Create a new array reference to trigger change detection
      this.dataSource = this.dataSource.map((item, index) => {
        if (index === i) {
          return { ...item, isNew: false };
        }
        return item;
      });
      
      // Save all changes to backend
      this.savePrompts();
    }
  }

  savePrompts() {
    this.loading = true;
    this.error = '';
    this.success = '';
    
    // Mark all new prompts as confirmed
    this.dataSource.forEach(row => row.isNew = false);
    
    // Extract just the text values for saving
    const promptValues = this.prompts.controls.map(control => control.value);
    
    this.systemPromptService.savePrompts(promptValues).subscribe({
      next: () => {
        this.success = 'Prompts saved!';
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: () => {
        this.error = 'Failed to save prompts.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }
}
