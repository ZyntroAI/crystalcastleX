import { Component, Input } from '@angular/core';

@Component({
  selector: 'app-button',
  template: `
    <button class="btn" (click)="handleClick()">{{ label }}</button>
  `,
  styles: [`
    .btn {
      padding: 8px 16px;
      background: #dd0031;
      color: white;
    }
  `]
})
export class ButtonComponent {
  @Input() label = "";

  handleClick() {
    console.log("Clicked");
  }
}
