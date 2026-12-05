import { Component, inject, signal, OnInit } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { Api } from '../../services/api';

@Component({
  selector: 'app-sidebar',
  imports: [
    RouterLink,
    RouterLinkActive,
    MatIconModule
  ],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.scss'
})
export class Sidebar implements OnInit {

  private api = inject(Api);

  connected = signal(false);

  links = [
    {
      label: 'Dashboard',
      path: '/',
      icon: 'dashboard'
    },
    {
      label: 'Upload document',
      path: '/upload',
      icon: 'upload_file'
    },
    {
      label: 'Documents',
      path: '/documents',
      icon: 'folder'
    },
    {
      label: 'Model performance',
      path: '/models',
      icon: 'analytics'
    }
  ];

  ngOnInit() {
    this.api.health().subscribe({
      next: () => this.connected.set(true),
      error: () => this.connected.set(false)
    });
  }
}
