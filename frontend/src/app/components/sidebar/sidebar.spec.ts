import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';
import { describe, it, expect, beforeEach, vi } from 'vitest';

import { Sidebar } from './sidebar';
import { Api } from '../../services/api';

describe('Sidebar', () => {
  const api = {
    health: vi.fn()
  };

  beforeEach(() => {
    vi.resetAllMocks();

    api.health.mockReturnValue(
      of({ status: 'healthy' })
    );

    TestBed.configureTestingModule({
      imports: [Sidebar],
      providers: [
        provideRouter([]),
        { provide: Api, useValue: api }
      ]
    });
  });

  it('should create', () => {
    const fixture = TestBed.createComponent(Sidebar);
    fixture.detectChanges();

    expect(fixture.componentInstance).toBeTruthy();
  });

  it('should display Papertrail branding', () => {
    const fixture = TestBed.createComponent(Sidebar);
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent)
      .toContain('Papertrail');
  });

  it('should check backend health', () => {
    const fixture = TestBed.createComponent(Sidebar);
    fixture.detectChanges();

    expect(api.health).toHaveBeenCalled();
    expect(fixture.componentInstance.connected()).toBe(true);
  });

  it('should handle an unavailable backend', () => {
    api.health.mockReturnValue(
      throwError(() => new Error('Backend unavailable'))
    );

    const fixture = TestBed.createComponent(Sidebar);
    fixture.detectChanges();

    expect(fixture.componentInstance.connected()).toBe(false);
  });
});
