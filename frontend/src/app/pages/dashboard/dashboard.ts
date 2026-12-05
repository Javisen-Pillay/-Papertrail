import {
  Component,
  inject,
  signal,
  computed,
  AfterViewInit,
  OnDestroy,
  ElementRef,
  ViewChild
} from '@angular/core';

import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { forkJoin } from 'rxjs';
import * as echarts from 'echarts';

import { Api } from '../../services/api';

import {
  DashboardStats,
  DocumentResult,
  ModelMetrics
} from '../../interfaces/document';

@Component({
  selector: 'app-dashboard',
  imports: [
    CommonModule,
    RouterLink,
    MatButtonModule,
    MatIconModule
  ],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class Dashboard implements AfterViewInit, OnDestroy {

  private api = inject(Api);

  stats = signal<DashboardStats | null>(null);
  documents = signal<DocumentResult[]>([]);
  models = signal<ModelMetrics[]>([]);
  error = signal('');
  loading = signal(true);

  bestF1 = computed(() =>
    Math.max(0, ...this.models().map(m => m.f1_score))
  );

  @ViewChild('categoryChart')
  categoryChart!: ElementRef<HTMLDivElement>;

  @ViewChild('modelChart')
  modelChart!: ElementRef<HTMLDivElement>;

  private charts: echarts.ECharts[] = [];
  private observer?: ResizeObserver;

  ngAfterViewInit() {

    forkJoin({
      stats: this.api.getStats(),
      documents: this.api.getDocuments(),
      models: this.api.getModels()
    }).subscribe({
      next: data => {

        this.stats.set(data.stats);
        this.documents.set(data.documents.slice(0, 5));
        this.models.set(data.models);
        this.loading.set(false);

        this.renderCharts();
      },
      error: () => {
        this.error.set('Unable to connect to the backend.');
        this.loading.set(false);
      }
    });
  }

  private renderCharts() {

    const categories = echarts.init(
      this.categoryChart.nativeElement
    );

    categories.setOption({
      color: ['#2563eb', '#14b8a6', '#8b5cf6', '#f59e0b', '#ec4899'],
      tooltip: { trigger: 'item' },
      legend: { bottom: 0 },
      series: [{
        type: 'pie',
        radius: ['45%', '70%'],
        center: ['50%', '43%'],
        data: Object.entries(
          this.stats()?.categories ?? {}
        ).map(([name, value]) => ({
          name,
          value
        }))
      }]
    });

    const models = echarts.init(
      this.modelChart.nativeElement
    );

    models.setOption({
      tooltip: { trigger: 'axis' },
      grid: {
        left: 110,
        right: 25,
        top: 15,
        bottom: 30
      },
      xAxis: {
        type: 'value',
        max: 100,
        axisLabel: {
          formatter: '{value}%'
        }
      },
      yAxis: {
        type: 'category',
        data: this.models().map(m => m.id)
      },
      series: [{
        type: 'bar',
        data: this.models().map(m =>
          Number((m.f1_score * 100).toFixed(2))
        ),
        itemStyle: {
          color: '#2563eb',
          borderRadius: [0, 5, 5, 0]
        }
      }]
    });

    this.charts = [categories, models];

    this.observer = new ResizeObserver(() => {
      this.charts.forEach(chart => chart.resize());
    });

    this.observer.observe(this.categoryChart.nativeElement);
    this.observer.observe(this.modelChart.nativeElement);
  }

  ngOnDestroy() {
    this.observer?.disconnect();
    this.charts.forEach(chart => chart.dispose());
  }
}
