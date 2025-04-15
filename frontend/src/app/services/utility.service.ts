import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class UtilityService {
  private readonly separator = '****************************************';

  appendLog(logContent: string, message: string): string {
    return `${logContent}${message}\n${this.separator}\n`;
  }

  mapSentimentToEmoji(sentiment?: string): string {
    if (!sentiment) {
      return '\u2753';
    }
    switch (sentiment.toLowerCase()) {
      case 'positive':
        return '\ud83d\ude0a';
      case 'neutral':
        return '\ud83d\ude10';
      case 'negative':
        return '\ud83d\ude1e';
      default:
        return '\u2753';
    }
  }
}
