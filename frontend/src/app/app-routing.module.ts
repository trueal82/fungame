import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { StartPageComponent } from './start-page/start-page.component';
import { PromptsComponent } from './prompts/prompts.component';
import { SystemPromptComponent } from './prompts/system-prompt/system-prompt.component';
import { ActorPromptsComponent } from './prompts/actor-prompts.component';

const routes: Routes = [
  { path: '', component: StartPageComponent },
  { path: 'system-prompt', component: SystemPromptComponent },
  { path: 'actor-prompts', component: ActorPromptsComponent }
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }
