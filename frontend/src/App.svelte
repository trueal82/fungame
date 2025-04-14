<script>
  import { onMount } from 'svelte';
  import { writable } from 'svelte/store';
  import axios from 'axios';
  import Button from '@smui/button';
  import Select from '@smui/select';
  import TextField from '@smui/textfield';
  import Switch from '@smui/switch';
  import Card from '@smui/card';

  const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:9999';

  let actors = [];
  let selectedActor = '';
  let actorImage = '';
  let context = 'default';
  let userInput = '';
  let debug = false;

  const fetchActors = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/actor`);
      actors = response.data.actors;
      if (actors.length > 0) {
        selectedActor = actors[0].name;
        actorImage = actors[0].image_url;
      }
    } catch (error) {
      console.error('Failed to fetch actors:', error);
    }
  };

  const updateActorImage = () => {
    const actor = actors.find(a => a.name === selectedActor);
    if (actor) {
      actorImage = actor.image_url;
    }
  };

  const sendEvent = async () => {
    if (debug) console.log('Sending event:', { userInput, selectedActor, context });
    try {
      const response = await axios.post(`${BACKEND_URL}/event`, {
        type: 'userInput',
        data: {
          text: userInput,
          actor: selectedActor,
          context
        }
      });
      console.log('Event response:', response.data);
    } catch (error) {
      console.error('Failed to send event:', error);
    }
  };

  onMount(fetchActors);
</script>

<main>
  <h1>Event Submission Form</h1>

  <Switch bind:checked={debug} label="Debug Mode" />

  <Card>
    <div slot="content">
      <Select bind:value={selectedActor} label="Actor" on:change={updateActorImage}>
        {#each actors as actor}
          <option value={actor.name}>{actor.name}</option>
        {/each}
      </Select>
      <Button on:click={fetchActors} variant="outlined">Refresh Actors</Button>
    </div>
  </Card>

  <Card>
    <div slot="content">
      <img src={actorImage} alt="Actor Image" style="max-width: 200px; max-height: 200px;" />
    </div>
  </Card>

  <Card>
    <div slot="content">
      <TextField bind:value={context} label="Context" />
    </div>
  </Card>

  <Card>
    <div slot="content">
      <TextField bind:value={userInput} label="Text Input" />
    </div>
  </Card>

  <Button on:click={sendEvent} variant="raised">Submit Event</Button>
</main>

<style>
  main {
    font-family: Arial, sans-serif;
    padding: 1rem;
  }

  img {
    display: block;
    margin-top: 1rem;
  }
</style>
