import { Routes } from '@angular/router';
import { StartPageComponent } from './start-page/start-page.component';
import { SystemPromptComponent } from './prompts/system-prompt.component';
import { ActorPromptsComponent } from './prompts/actor-prompts.component';

export const routes: Routes = [
  { path: '', component: StartPageComponent },
  { path: 'system-prompt', component: SystemPromptComponent },
  { path: 'actor-prompts', component: ActorPromptsComponent }
];
