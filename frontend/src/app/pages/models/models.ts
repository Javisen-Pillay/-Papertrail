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
import * as echarts from 'echarts';

import { Api } from '../../services/api';
import { ModelMetrics } from '../../interfaces/document';

@Component({
  selector: 'app-models',
  imports: [CommonModule],
  templateUrl: './models.html',
  styleUrl: './models.scss'
})
export class Models implements AfterViewInit, OnDestroy {

  private api = inject(Api);

  models = signal<ModelMetrics[]>([]);
  error = signal('');
  loading = signal(true);

  bestModel = computed<ModelMetrics | undefined>(() =>
    [...this.models()].sort(
      (a, b) => b.f1_score - a.f1_score
    )[0]
  );

  @ViewChild('comparisonChart')
  comparisonChart!: ElementRef<HTMLDivElement>;

  private chart?: echarts.ECharts;
  private observer?: ResizeObserver;

  ngAfterViewInit() {
    this.api.getModels().subscribe({
      next: models => {
        this.models.set(models);
        this.loading.set(false);
        this.renderChart();
      },
      error: () => {
        this.error.set('Unable to load model metrics.');
        this.loading.set(false);
      }
    });
  }

  private renderChart() {

    this.chart = echarts.init(
      this.comparisonChart.nativeElement
    );

    const metrics = [
      { name: 'Accuracy', key: 'accuracy' },
      { name: 'Precision', key: 'precision' },
      { name: 'Recall', key: 'recall' },
      { name: 'F1 score', key: 'f1_score' }
    ] as const;

    this.chart.setOption({
      color: ['#2563eb', '#14b8a6', '#f59e0b', '#8b5cf6'],
      tooltip: { trigger: 'axis' },
      legend: { top: 0 },
      grid: {
        left: 55,
        right: 25,
        top: 55,
        bottom: 50
      },
      xAxis: {
        type: 'category',
        data: this.models().map(model => model.id)
      },
      yAxis: {
        type: 'value',
        max: 100,
        axisLabel: {
          formatter: '{value}%'
        }
      },
      series: metrics.map(metric => ({
        name: metric.name,
        type: 'bar',
        data: this.models().map(model =>
          Number((model[metric.key] * 100).toFixed(2))
        ),
        itemStyle: {
          borderRadius: [4, 4, 0, 0]
        }
      }))
    });

    this.observer = new ResizeObserver(() =>
      this.chart?.resize()
    );

    this.observer.observe(
      this.comparisonChart.nativeElement
    );
  }

  ngOnDestroy() {
    this.observer?.disconnect();
    this.chart?.dispose();
  }
}
