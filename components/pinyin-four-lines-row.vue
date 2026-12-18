<!--
  @file pinyin-four-lines-row.vue
  @layer L1 表现层
  @description UI 组件源文件：pinyin-four-lines-row.vue
  @software 萌萌识字移动应用软件 V1.0
  @copyright Copyright (c) 2026 陶流昌. All Rights Reserved.
-->
<template>

	<view

		class="pflr"

		:class="[

			'pflr--' + size,

			ink === 'poly' ? 'pflr--ink-poly' : '',

			ink === 'plain' ? 'pflr--ink-plain' : '',

			{

				'pflr--metric-shift': metricShift,

				'pflr--reading-glow': highlightColumnIndex >= 0,

				'pflr--auto-wrap': autoWrap,

				'pflr--shrink-fit': shrinkToFit,

				'pflr--interactive-mode': interactive

			}

		]"

		:style="fitRootStyle"

	>

		<view

			v-for="(line, li) in layoutLines"

			:key="'pflr-line-' + li"

			class="pflr-line-block"

		>

			<view class="pflr-sheet" :style="sheetColorStyle">

				<view class="pflr-lines" aria-hidden="true">

					<view class="pflr-line-top"></view>

					<view class="pflr-line-dash"></view>

					<view class="pflr-line-base"></view>

					<view class="pflr-line-bottom"></view>

				</view>

				<view class="pflr-cols">

					<view

						v-for="(col, ci) in line.cells"

						:key="col.empty ? 'pflr-e-' + li + '-' + ci : li + '-' + col.index + '-' + col.syl"

						class="pflr-cell"

						:class="{

							'pflr-cell--interactive': interactive && !col.empty,

							'pflr-cell--empty': col.empty,

							'pflr-cell--reading': highlightColumnIndex === col.index && !col.empty

						}"

						:id="cellDomId(col)"

						:style="cellFlexStyle(col, line)"

						@tap="onCellTap($event, col)"

					>

						<view v-if="col.empty" class="pflr-cell-spacer" />

						<view v-else class="pflr-write-area">

							<view class="pflr-glyphs-row">

								<text

									v-for="(g, gi) in col.glyphs"

									:key="gi + '-' + g.ch"

									class="pflr-glyph"

									:class="[

										glyphFontClass,

										'pflr-glyph--' + g.kind,

										{ 'pflr-glyph--alph-metric': g.alphMetricFix }

									]"

								>{{ g.ch }}</text>

							</view>

						</view>

					</view>

				</view>

			</view>

		</view>

	</view>

</template>



<script>

import { splitPinyinSyllableGlyphs } from '@/utils/pinyin-writing-standard.js'

import { ensurePinyinFontLoaded } from '@/utils/pinyin-font-loader.js'

import {

	buildFourLinesRowLayout,

	maxUnitsPerRowForWidth

} from '@/utils/pinyin-four-lines-layout.js'



/** 手机 / App 端 text 行盒下沉，需相对桌面 H5 略上移才能贴第三线（基线） */

const PFLR_CELL_H_RPX = {

	compact: 88,

	grid: 144,

	tone: 116,

	md: 58,

	lg: 80,

	xl: 116

}



function detectPinyinMetricShift() {

	try {

		const sys = uni.getSystemInfoSync()

		const p = String(sys.platform || '').toLowerCase()

		if (p === 'android' || p === 'ios') return true

		if (p === 'devtools') return true

		const w = Number(sys.windowWidth) || 0

		if (w > 0 && w < 768 && p !== 'windows' && p !== 'mac' && p !== 'linux') return true

		return false

	} catch (_) {

		return false

	}

}



export default {

	name: 'PinyinFourLinesRow',

	data() {

		return {

			metricShift: detectPinyinMetricShift(),

			containerWidthPx: 0,

			unitOverrides: {},

			_layoutPass: 0,

			/** shrinkToFit：相对基准格高的缩放（1=不缩） */

			fitScale: 1,

			_shrinkPass: 0,

			/** 上次 syllables 内容指纹，避免父级重渲染传入新数组时误重置放大 */

			_syllablesFinger: ''

		}

	},

	props: {

		syllables: {

			type: Array,

			default: () => []

		},

		size: {

			type: String,

			default: 'md'

		},

		/** 保留兼容（由 autoWrap 布局替代固定最小宽） */

		minWidthPx: {

			type: Number,

			default: 96

		},

		interactive: {

			type: Boolean,

			default: false

		},

		highlightColumnIndex: {

			type: Number,

			default: -1

		},

		sheetBg: {

			type: String,

			default: ''

		},

		sheetBd: {

			type: String,

			default: ''

		},

		fontClass: {

			type: String,

			default: 'font-pinyin',

			validator: (v) => ['font-pinyin', 'font-pinyin-step', 'pinyin', 'step'].includes(String(v || ''))

		},

		/**
		 * 音节墨色：默认保持组件原色；poly 多音蓝；plain 非多音黑
		 * @values '' | 'poly' | 'plain'
		 */
		ink: {

			type: String,

			default: '',

			validator: (v) => ['', 'poly', 'plain'].includes(String(v || ''))

		},

		/** 为 true 时按音节宽度分格，超宽放大、一行放不下自动换到下一格行 */

		autoWrap: {

			type: Boolean,

			default: true

		},

		/** 一行最多音节数（autoWrap 时） */

		maxPerRow: {

			type: Number,

			default: 6

		},

		/** 与外层锚点 id 一致，供连读定位格子（如 pyar-initial-0-0） */

		scrollAnchorId: {

			type: String,

			default: ''

		},

		/**

		 * 单行均分格子时，字形溢出则自动缩小 --pfl-cell-h，保证不换行不叠字

		 */

		shrinkToFit: {

			type: Boolean,

			default: false

		},

		/** shrinkToFit 基准格高（rpx）；0 则用 size 默认值；首页 tone 可传 168 */

		cellHeightRpx: {

			type: Number,

			default: 0

		},

		/**

		 * 未自动换行时按 widthUnits 比例分宽（短音节窄、长音节宽），

		 * 与换行模式同一套占位，避免等分格 + shrink 导致行间字号不一致

		 */

		flexByWidth: {

			type: Boolean,

			default: false

		}

	},

	created() {

		ensurePinyinFontLoaded()

		this._syllablesFinger = this.syllablesFinger(this.syllables)

	},

	mounted() {

		this.scheduleMeasure()

	},

	beforeDestroy() {

		if (this._measureTimer != null) {

			clearTimeout(this._measureTimer)

			this._measureTimer = null

		}

	},

	watch: {

		syllables: {

			handler(next) {

				const finger = this.syllablesFinger(next)

				/** 点读改 highlight 时父模板常新建数组，内容未变则勿把 fitScale 打回 1（否则三字母格会「突然放大」） */

				if (finger === this._syllablesFinger) return

				this._syllablesFinger = finger

				this.unitOverrides = {}

				this._layoutPass = 0

				this.fitScale = 1

				this._shrinkPass = 0

				this.scheduleMeasure()

			},

			deep: true

		},

		size() {

			this.fitScale = 1

			this._shrinkPass = 0

			this.scheduleMeasure()

		},

		fontClass() {

			this.scheduleMeasure()

		},

		autoWrap() {

			this.unitOverrides = {}

			this._layoutPass = 0

			this.scheduleMeasure()

		}

	},

	computed: {

		glyphFontClass() {

			const v = String(this.fontClass || 'font-pinyin')

			if (v === 'step' || v === 'font-pinyin-step') return 'font-pinyin-step'

			return 'font-pinyin'

		},

		list() {

			const raw = Array.isArray(this.syllables) ? this.syllables : []

			if (!raw.length) return ['—']

			const hasReal = raw.some((s) => s != null && String(s).trim())

			if (!hasReal) return ['—']

			return raw.map((s) => {

				if (s == null) return null

				const t = String(s).trim()

				return t === '' ? null : t

			})

		},

		sheetColorStyle() {

			const bg = String(this.sheetBg || '').trim()

			const bd = String(this.sheetBd || '').trim()

			if (!bg && !bd) return {}

			const style = {}

			if (bg) style.backgroundColor = bg

			if (bd) {

				style.borderWidth = '1rpx'

				style.borderStyle = 'solid'

				style.borderColor = bd

				style.borderRadius = '8rpx'

			}

			return style

		},

		columns() {

			return this.list.map((syl, index) => {

				if (syl == null) {

					return { syl: '', glyphs: [], empty: true, index }

				}

				const raw = String(syl || '').trim()

				if (!raw) {

					return { syl: '', glyphs: [], empty: true, index }

				}

				const list = splitPinyinSyllableGlyphs(raw).filter((g) => g.ch)

				const glyphs = list.length

					? list

					: raw

						? [{ ch: raw, kind: 'mid', alphMetricFix: false }]

						: [{ ch: '—', kind: 'mid', alphMetricFix: false }]

				return { syl: raw, glyphs, empty: false, index }

			})

		},

		fitBaseCellHRpx() {

			const forced = Number(this.cellHeightRpx)

			if (Number.isFinite(forced) && forced > 0) return forced

			return PFLR_CELL_H_RPX[this.size] || PFLR_CELL_H_RPX.md

		},

		fitRootStyle() {

			if (!this.shrinkToFit) return {}

			const h = Math.max(48, Math.round(this.fitBaseCellHRpx * this.fitScale))

			return { '--pfl-cell-h': h + 'rpx' }

		},

		effectiveMaxUnitsPerRow() {

			if (!this.autoWrap) return 99

			return maxUnitsPerRowForWidth(this.containerWidthPx, this.size)

		},

		layoutLines() {

			if (!this.autoWrap) {

				if (this.flexByWidth) {

					return buildFourLinesRowLayout(this.columns, {

						maxUnitsPerRow: 999,

						maxPerRow: Math.max(this.columns.length, 1),

						unitOverrides: this.unitOverrides

					})

				}

				const cells = this.columns.map((c) => ({ ...c, widthUnits: 1 }))

				return [{ cells, totalUnits: cells.length || 1 }]

			}

			return buildFourLinesRowLayout(this.columns, {

				maxUnitsPerRow: this.effectiveMaxUnitsPerRow,

				maxPerRow: this.maxPerRow,

				unitOverrides: this.unitOverrides

			})

		}

	},

	methods: {

		syllablesFinger(list) {

			if (!Array.isArray(list)) return ''

			return list.map((s) => String(s == null ? '' : s)).join('\u0001')

		},

		cellDomId(col) {

			if (!col || col.empty) return ''

			const base = String(this.scrollAnchorId || '').trim()

			if (!base) return ''

			return `${base}-ci-${col.index}`

		},

		cellFlexStyle(col, line) {

			if (!this.autoWrap && !this.flexByWidth) {

				return { flex: '1 1 0%' }

			}

			const u = Math.max(1, Number(col.widthUnits) || 1)

			return { flex: `${u} ${u} 0%` }

		},

		scheduleMeasure() {

			if (!this.autoWrap && !this.shrinkToFit) return

			if (this._measureTimer != null) clearTimeout(this._measureTimer)

			this._measureTimer = setTimeout(() => {

				this._measureTimer = null

				if (this.shrinkToFit) this.measureShrinkToFit()

				else this.measureLayout()

			}, 120)

		},

		measureShrinkToFit() {

			if (!this.shrinkToFit || this._shrinkPass >= 8) return

			const query = uni.createSelectorQuery().in(this)

			query.select('.pflr').boundingClientRect()

			query.selectAll('.pflr-cell:not(.pflr-cell--empty)').boundingClientRect()

			query.selectAll('.pflr-glyphs-row').boundingClientRect()

			query.exec((res) => {

				if (!res || !res.length) return

				const root = res[0]

				const cells = res[1] || []

				const glyphs = res[2] || []

				if (root && root.width > 0) this.containerWidthPx = root.width

				if (!cells.length || !glyphs.length) return

				let worst = 1

				const n = Math.min(cells.length, glyphs.length)

				for (let i = 0; i < n; i++) {

					const cell = cells[i]

					const row = glyphs[i]

					if (!cell || !row || !row.width || !cell.width) continue

					const ratio = (row.width + 8) / cell.width

					if (ratio > worst) worst = ratio

				}

				this._shrinkPass += 1

				if (worst > 1.02 && this.fitScale > 0.5) {

					const next = Math.max(0.5, (this.fitScale / worst) * 0.97)

					if (next < this.fitScale - 0.01) {

						this.fitScale = next

						this.$nextTick(() => this.scheduleMeasure())

					}

				}

			})

		},

		measureLayout() {

			if (!this.autoWrap || this._layoutPass >= 3) return

			const query = uni.createSelectorQuery().in(this)

			query.select('.pflr').boundingClientRect()

			query.selectAll('.pflr-cell:not(.pflr-cell--empty)').boundingClientRect()

			query.selectAll('.pflr-glyphs-row').boundingClientRect()

			query.exec((res) => {

				if (!res || !res.length) return

				const root = res[0]

				const cells = res[1] || []

				const glyphs = res[2] || []

				if (root && root.width > 0) {

					this.containerWidthPx = root.width

				}

				if (!cells.length || !glyphs.length) return

				const next = { ...this.unitOverrides }

				let changed = false

				const nonEmpty = this.columns.filter((c) => !c.empty)

				const n = Math.min(cells.length, glyphs.length, nonEmpty.length)

				for (let i = 0; i < n; i++) {

					const cell = cells[i]

					const row = glyphs[i]

					const col = nonEmpty[i]

					if (!cell || !row || !col || !row.width || !cell.width) continue

					const idx = col.index

					const pad = 6

					if (row.width + pad > cell.width) {

						const hi = this.highlightColumnIndex

						if (hi >= 0 && idx === hi) continue

						const ratio = (row.width + pad) / cell.width

						const need = Math.max(next[idx] || 1, ratio * 1.08)

						if (need > (next[idx] || 1) + 0.02) {

							next[idx] = need

							changed = true

						}

					}

				}

				this._layoutPass += 1

				if (changed) {

					this.unitOverrides = next

					this.$nextTick(() => this.scheduleMeasure())

				}

			})

		},

		onCellTap(ev, col) {

			if (!this.interactive || !col || col.empty) return

			const syl = String(col.syl || '').trim()

			if (!syl) return

			this.$emit('cell-click', { index: col.index, syllable: syl })

			if (ev && typeof ev.stopPropagation === 'function') ev.stopPropagation()

		}

	}

}

</script>



<style scoped>

/* 四线三格多列：各 size 字高；整行 translateY 与格高成比例，底缘对齐基线 */

.pflr {

	--pfl-cell-h: 58rpx;

	/** 正值下移：em 盒底贴基线时拉丁字母视觉偏高，略坐下 */
	--pfl-baseline-shift: 0.02;

	width: 100%;

	box-sizing: border-box;

	min-width: 0;

}

/* 课次字卡等：由外层 cell-py-row 点读，四线格不拦截触摸 */

.pflr:not(.pflr--interactive-mode) {

	pointer-events: none;

}



.pflr-line-block + .pflr-line-block {

	margin-top: 12rpx;

}



.pflr--metric-shift {

	--pfl-baseline-shift: 0.02;

}



.pflr-sheet {

	position: relative;

	box-sizing: border-box;

	width: 100%;

	overflow: visible;

}



.pflr-lines {

	position: absolute;

	left: 0;

	top: 0;

	right: 0;

	bottom: 0;

	pointer-events: none;

	box-sizing: border-box;

}



.pflr-line-top {

	position: absolute;

	left: 0;

	right: 0;

	top: 0;

	border-top: 1rpx solid #5d7a91;

}



.pflr-line-dash {

	position: absolute;

	left: 0;

	right: 0;

	top: calc(100% / 3);

	height: 0;

	border-top: 1rpx dashed rgba(90, 118, 138, 0.75);

}



.pflr-line-base {

	position: absolute;

	left: 0;

	right: 0;

	top: calc(200% / 3);

	height: 0;

	border-top: 2rpx solid #3d5266;

}



.pflr-line-bottom {

	position: absolute;

	left: 0;

	right: 0;

	bottom: 0;

	border-bottom: 1rpx solid #5d7a91;

}



.pflr-cols {

	position: absolute;

	left: 0;

	top: 0;

	right: 0;

	bottom: 0;

	display: flex;

	flex-direction: row;

	flex-wrap: nowrap;

	align-items: stretch;

	z-index: 1;

	box-sizing: border-box;

	overflow: visible;

}



.pflr--auto-wrap .pflr-cell {

	flex: 1 1 0%;

	min-width: 0;

}



.pflr-cell {

	position: relative;

	box-sizing: border-box;

	border-right: 1rpx solid rgba(125, 154, 173, 0.45);

	overflow: visible;

}



.pflr-cell:last-child {

	border-right: none;

}



.pflr-cell--empty {

	pointer-events: none;

	flex: 1 1 0% !important;

	min-width: 0 !important;

	max-width: none !important;

}



.pflr-cell-spacer {

	position: absolute;

	left: 0;

	top: 0;

	right: 0;

	bottom: 0;

}



.pflr-cell--interactive {

	z-index: 2;

}

.pflr-cell--interactive:active {

	opacity: 0.92;

}

.pflr-cell--interactive .pflr-glyphs-row,

.pflr-cell--interactive .pflr-glyph {

	pointer-events: none;

}



.pflr-cell--reading {

	z-index: 2;

	background-color: rgba(255, 236, 246, 0.5);

	box-shadow: inset 0 0 0 3rpx rgba(255, 138, 171, 0.65);

}



.pflr-cell--reading .pflr-write-area {

	filter: none;

}



.pflr-cell--reading .pflr-glyphs-row {

	transform: translateY(calc(var(--pfl-cell-h) * var(--pfl-baseline-shift)));

}



.pflr-cell--reading .pflr-glyph {

	color: #c44d6a;

}



.pflr-glyph--tone {

	font-size: 1em;

	line-height: 1;

	font-weight: normal;

}



.pflr-cell--reading .pflr-glyph--tone {

	color: #c44d6a;

}



.pflr-write-area {

	position: absolute;

	left: 4rpx;

	right: 4rpx;

	top: 0;

	height: calc(200% / 3);

	display: flex;

	flex-direction: column;

	justify-content: flex-end;

	align-items: center;

	box-sizing: border-box;

	overflow: visible;

}



.pflr-glyphs-row {

	display: flex;

	flex-direction: row;

	flex-wrap: nowrap;

	align-items: flex-end;

	justify-content: center;

	box-sizing: border-box;

	line-height: 0;

	max-width: 100%;

	overflow: visible;

	transform: translateY(calc(var(--pfl-cell-h) * var(--pfl-baseline-shift)));

}



.pflr-glyph {

	display: inline-block;

	vertical-align: bottom;

	flex-shrink: 0;

	color: #1e3a4c;

	line-height: 1;

	letter-spacing: 0;

}

.pflr--ink-poly .pflr-glyph {
	color: #2f6fed;
}

.pflr--ink-plain .pflr-glyph {
	color: #1a1a1a;
}



.pflr-glyph--asc,

.pflr-glyph--desc,

.pflr-glyph--mid,

.pflr-glyph--tone {

	position: relative;

}



.pflr-glyph--alph-metric {

	font-size: 0.88em;

}



.pflr--compact {

	--pfl-cell-h: 88rpx;

}



.pflr--compact .pflr-sheet {

	height: var(--pfl-cell-h);

}



.pflr--compact .pflr-glyphs-row,

.pflr--compact .pflr-glyph {

	font-size: calc(var(--pfl-cell-h) * 35 / 44);

}



.pflr--grid {

	--pfl-cell-h: 144rpx;

}



.pflr--grid .pflr-sheet {

	height: var(--pfl-cell-h);

}



.pflr--grid .pflr-glyphs-row,

.pflr--grid .pflr-glyph {

	font-size: calc(var(--pfl-cell-h) * 56 / 72);

}



.pflr--tone {

	--pfl-cell-h: 116rpx;

	--pfl-tone-mark-scale: 1;

}



.pflr--tone .pflr-sheet {

	height: var(--pfl-cell-h);

	border-radius: 12rpx;

}



.pflr--tone .pflr-glyphs-row,

.pflr--tone .pflr-glyph {

	font-size: calc(var(--pfl-cell-h) * 56 / 72);

}



.pflr--tone .pflr-glyph--tone {

	font-size: calc(var(--pfl-cell-h) * 56 / 72 * var(--pfl-tone-mark-scale));

}



.pflr--tone .pflr-cell--reading .pflr-glyphs-row {

	transform: translateY(calc(var(--pfl-cell-h) * var(--pfl-baseline-shift)));

}



.pflr--md {

	--pfl-cell-h: 58rpx;

}



.pflr--md .pflr-sheet {

	height: var(--pfl-cell-h);

}



.pflr--md .pflr-glyphs-row,

.pflr--md .pflr-glyph {

	font-size: calc(var(--pfl-cell-h) * 42 / 58);

}



.pflr--lg {

	--pfl-cell-h: 80rpx;

}



.pflr--lg .pflr-sheet {

	height: var(--pfl-cell-h);

}



.pflr--lg .pflr-glyphs-row,

.pflr--lg .pflr-glyph {

	font-size: calc(var(--pfl-cell-h) * 51 / 80);

}



.pflr--xl {

	--pfl-cell-h: 116rpx;

}



.pflr--xl .pflr-sheet {

	height: var(--pfl-cell-h);

}



.pflr--xl .pflr-glyphs-row,

.pflr--xl .pflr-glyph {

	font-size: calc(var(--pfl-cell-h) * 44 / 58);

}

</style>


