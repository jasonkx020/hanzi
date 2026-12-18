<!--
  @file index.vue
  @layer L1 表现层
  @description 路由页面源文件：index.vue
  @software 萌萌识字移动应用软件 V1.0
  @copyright Copyright (c) 2026 陶流昌. All Rights Reserved.
-->
<template>
	<view
		class="page tab-page-shell tab-root-page pinyin-page"
		:class="{ 'pinyin-page--letters': isLetterPinyinTab }"
		:style="tabPageStyle"
	>
		<meng-status-bar-spacer :height-px="statusBarHeight" />

		<view class="tab-dock-overlap pinyin-dock">
			<view class="tab-dock-panel pinyin-dock-panel">
				<!-- 占位：fixed 吸顶时撑开原位，避免内容上跳（Android 7 无可靠 sticky） -->
				<view
					v-if="pinyinStickyPinned"
					class="pinyin-sticky-spacer"
					:style="{ height: pinyinStickySpacerPx + 'px' }"
				/>
				<view
					class="pinyin-sticky-head"
					:class="{ 'pinyin-sticky-head--pinned': pinyinStickyPinned }"
					:style="pinyinStickyHeadStyle"
				>
					<scroll-view scroll-x class="pinyin-tab-scroll" :show-scrollbar="false">
						<view class="pinyin-tab-row">
							<view
								v-for="item in tabList"
								:key="item"
								class="pinyin-tab-chip"
								:class="{ 'pinyin-tab-chip--on': activeTab === item }"
								@tap.stop="onPickTab(item)"
							>
								<text class="pinyin-tab-chip-emoji">{{ tabEmoji(item) }}</text>
								<text class="pinyin-tab-chip-text">{{ tabChipLabel(item) }}</text>
							</view>
						</view>
					</scroll-view>
				</view>

				<view
					class="pinyin-scroll-wrap"
					:class="{ 'pinyin-scroll-wrap--letters': isLetterPinyinTab }"
				>
					<view v-if="isLetterPinyinTab" class="pinyin-body">
						<view
							class="pinyin-content"
							:class="{ 'pinyin-content--pending': pinyinTabPending }"
						>
			<view v-if="mountedTabs['声母']" v-show="activeTab === '声母'" class="pinyin-tab-panel">
				<view
					v-for="sec in tabViewInitial"
					:key="sec.title"
					class="vowel-block"
					:class="{ 'vowel-block--reading': autoReadSectionActive(sec.si, 'initial') }"
				>
					<text class="vowel-block-title">{{ sec.title }}</text>
					<view class="pinyin-homework-strip">
						<view
							v-for="row in sec.rows"
							:key="row.scrollId"
							class="pinyin-chunk-anchor"
						>
							<view :id="row.scrollPadId" class="pinyin-mascot-scroll-pad" />
							<view
								:id="row.scrollId"
								class="pinyin-homework-wrap"
								:class="{ 'pinyin-homework-wrap--reading': autoReadChunkActive('initial', sec.si, row.ri, row.chunk) }"
							>
								<pinyin-four-lines-row
									size="grid"
									interactive
									:flex-by-width="true"
									:cell-height-rpx="116"
									:scroll-anchor-id="row.scrollId"
									:sheet-bg="row.sheetBg"
									:sheet-bd="row.sheetBd"
									:highlight-column-index="autoReadHighlightCol('initial', sec.si, row.ri, row.chunk)"
									:syllables="row.chunk"
									font-class="font-pinyin-step"
									@cell-click="onHomeworkCellSpeak"
								/>
							</view>
						</view>
					</view>
				</view>
			</view>
			<view v-if="mountedTabs['韵母']" v-show="activeTab === '韵母'" class="pinyin-tab-panel">
				<view
					v-for="sec in tabViewVowel"
					:key="sec.title"
					class="vowel-block"
					:class="{ 'vowel-block--reading': autoReadSectionActive(sec.si, 'vowel') }"
				>
					<text class="vowel-block-title">{{ sec.title }}</text>
					<view class="pinyin-homework-strip">
						<view
							v-for="row in sec.rows"
							:key="row.scrollId"
							class="pinyin-chunk-anchor"
						>
							<view :id="row.scrollPadId" class="pinyin-mascot-scroll-pad" />
							<view
								:id="row.scrollId"
								class="pinyin-homework-wrap"
								:class="{ 'pinyin-homework-wrap--reading': autoReadChunkActive('vowel', sec.si, row.ri, row.chunk) }"
							>
								<pinyin-four-lines-row
									size="grid"
									interactive
									:flex-by-width="true"
									:cell-height-rpx="116"
									:scroll-anchor-id="row.scrollId"
									:sheet-bg="row.sheetBg"
									:sheet-bd="row.sheetBd"
									:highlight-column-index="autoReadHighlightCol('vowel', sec.si, row.ri, row.chunk)"
									:syllables="row.chunk"
									font-class="font-pinyin-step"
									@cell-click="onHomeworkCellSpeak"
								/>
							</view>
						</view>
					</view>
				</view>
			</view>
			<view v-if="mountedTabs['音调']" v-show="activeTab === '音调'" class="pinyin-tab-panel pinyin-tab-panel--tone">
				<view v-for="block in toneTabBlocksData" :key="block.key" class="vowel-block vowel-block--tone">
					<text class="vowel-block-title">{{ block.title }}</text>
					<view class="tone-wrap">
						<view class="tone-header-row">
							<view
								v-for="meta in toneColumnMeta"
								:key="block.key + '-th-' + meta.tone"
								class="tone-head-cell"
								:style="toneHeadCellStyle(meta)"
							>
								<text class="tone-head-symbol" :style="{ color: meta.color }">{{ meta.symbol }}</text>
								<text class="tone-head-label" :style="{ color: meta.color }"
									>{{ meta.label }}{{ meta.kidLabel }}</text
								>
							</view>
						</view>
						<view
							v-for="(row, rowIdx) in block.rows"
							:key="block.key + '-row-' + row.bareStem"
							class="pinyin-chunk-anchor tone-data-row"
							:class="{ 'tone-data-row--reading': autoReadToneRowActive(block.key, rowIdx) }"
						>
							<view
								:id="autoReadScrollPadIdForToneRow(block.key, rowIdx)"
								class="pinyin-mascot-scroll-pad"
							/>
							<view
								:id="autoReadScrollIdForToneRow(block.key, rowIdx)"
								class="tone-data-row-inner"
							>
								<view class="tone-stem-row">
									<view
										class="tone-stem-chip"
										:style="{ backgroundColor: row.cat.bg, borderColor: row.cat.bd }"
									>
										<pinyin-four-lines-row
											class="tone-stem-pflr"
											size="compact"
											interactive
											:auto-wrap="false"
											shrink-to-fit
											:cell-height-rpx="88"
											:syllables="[row.stemLabel]"
											font-class="font-pinyin-step"
											@cell-click="onToneStemClick(row)"
										/>
									</view>
								</view>
								<view class="pinyin-homework-wrap tone-pflr-wrap">
									<pinyin-four-lines-row
										size="tone"
										interactive
										:auto-wrap="false"
										:flex-by-width="true"
										:cell-height-rpx="116"
										:scroll-anchor-id="autoReadScrollIdForToneRow(block.key, rowIdx)"
										:highlight-column-index="autoReadToneHighlightCol(block.key, rowIdx)"
										:syllables="toneRowDisplays(row)"
										font-class="font-pinyin-step"
										@cell-click="onToneHomeworkCell(row, $event)"
									/>
								</view>
							</view>
						</view>
					</view>
				</view>
			</view>
			<view v-if="mountedTabs['整体认读']" v-show="activeTab === '整体认读'" class="pinyin-tab-panel">
				<view
					v-for="sec in tabViewWhole"
					:key="sec.title"
					class="vowel-block"
					:class="{ 'vowel-block--reading': autoReadSectionActive(sec.si, 'whole') }"
				>
					<text class="vowel-block-title">{{ sec.title }}</text>
					<view class="pinyin-homework-strip">
						<view
							v-for="row in sec.rows"
							:key="row.scrollId"
							class="pinyin-chunk-anchor"
						>
							<view :id="row.scrollPadId" class="pinyin-mascot-scroll-pad" />
							<view
								:id="row.scrollId"
								class="pinyin-homework-wrap"
								:class="{ 'pinyin-homework-wrap--reading': autoReadChunkActive('whole', sec.si, row.ri, row.chunk) }"
							>
								<pinyin-four-lines-row
									size="grid"
									interactive
									:flex-by-width="true"
									:cell-height-rpx="116"
									:scroll-anchor-id="row.scrollId"
									:sheet-bg="row.sheetBg"
									:sheet-bd="row.sheetBd"
									:highlight-column-index="autoReadHighlightCol('whole', sec.si, row.ri, row.chunk)"
									:syllables="row.chunk"
									font-class="font-pinyin-step"
									@cell-click="onHomeworkCellSpeak"
								/>
							</view>
						</view>
					</view>
				</view>
			</view>
						</view>
					</view>
					<scroll-view
						v-else
						scroll-y
						class="pinyin-scroll"
						:style="pinyinScrollStyle"
						:scroll-top="pinyinScrollTop"
						:enable-flex="true"
						scroll-with-animation
						@scroll="onPinyinScroll"
					>
						<view class="pinyin-content">
							<view
								v-if="blendTrainingEnabled && mountedTabs['拼读练习']"
								v-show="activeTab === '拼读练习'"
								class="pinyin-tab-panel pinyin-homework-strip"
							>
								<view class="drill-practice-bar">
									<text class="drill-practice-hint clamp-2">{{ drillPracticeHintChild }}</text>
									<view
										class="drill-practice-shuffle"
										:class="{ 'drill-practice-shuffle--busy': drillPracticeLoading }"
										@click="refreshDrillPracticePool(true)"
									>
										<text class="drill-practice-shuffle-emoji">🎲</text>
										<text class="drill-practice-shuffle-text">{{
											drillPracticeLoading ? '换一批…' : '换一批'
										}}</text>
									</view>
								</view>
								<view
									v-for="row in tabViewDrillRows"
									:key="row.scrollId"
									class="pinyin-chunk-anchor"
								>
									<view :id="row.scrollPadId" class="pinyin-mascot-scroll-pad" />
									<view
										:id="row.scrollId"
										class="pinyin-homework-wrap pinyin-homework-wrap--drill-one"
										:class="{
											'pinyin-homework-wrap--reading': autoReadChunkActive('drill', 0, row.ri, row.chunk)
										}"
									>
										<pinyin-four-lines-row
											size="tone"
											interactive
											:auto-wrap="false"
											:flex-by-width="true"
											:cell-height-rpx="116"
											:scroll-anchor-id="row.scrollId"
											:sheet-bg="row.sheetBg"
											:sheet-bd="row.sheetBd"
											:highlight-column-index="autoReadHighlightCol('drill', 0, row.ri, row.chunk)"
											:syllables="row.chunk"
											@cell-click="onHomeworkCellSpeak"
										/>
									</view>
								</view>
							</view>
						</view>
					</scroll-view>
				</view>
			</view>
		</view>

		<!-- 底栏挂在页面根下 + px 定位，避免 Android 7 在 dock 内 fixed/calc 失效滚到页头 -->
		<view class="pinyin-footer" :style="pinyinFooterStyle">
			<view class="pinyin-quick-row">
				<view class="pinyin-quick-btn pinyin-quick-btn--drill" @click="goDrill">
					<text class="pinyin-quick-emoji">🎯</text>
					<text class="pinyin-quick-label">拼音闯关</text>
				</view>
				<view
					class="pinyin-quick-btn pinyin-quick-btn--autoread"
					:class="{ 'pinyin-quick-btn--autoread-on': autoReadRunning }"
					@click="toggleAutoReadChain"
				>
					<text class="pinyin-quick-emoji">{{ autoReadRunning ? '⏹' : '▶️' }}</text>
					<text class="pinyin-quick-label">{{ autoReadRunning ? '停下来' : '一起读' }}</text>
				</view>
			</view>
		</view>

		<!-- 首次进入：两步轻量引导，只出现一次 -->
		<view v-if="showPinyinGuide" class="pinyin-guide-mask" @touchmove.stop.prevent>
			<view class="pinyin-guide-card" @click.stop>
				<text class="pinyin-guide-title">{{ pinyinGuideTitle }}</text>
				<text class="pinyin-guide-desc">{{ pinyinGuideDesc }}</text>
				<view class="pinyin-guide-btn" @click="onPinyinGuideNext">
					<text class="pinyin-guide-btn-txt">{{ pinyinGuideBtnText }}</text>
				</view>
			</view>
		</view>

		<!-- 连读跳动 logo：fixed 全屏层，置于页面 DOM 末尾以保证盖在最上 -->
		<view
			v-if="autoReadRunning && pinyinMascotReady"
			class="pinyin-mascot-layer"
		>
			<view
				class="pinyin-mascot-wrap"
				:class="{ 'pinyin-mascot-wrap--settled': pinyinMascotPosReady }"
				:style="pinyinMascotStyle"
			>
				<view class="pinyin-mascot-hit" @click.stop="onPinyinMascotTap">
					<image
						class="pinyin-mascot"
						:class="pinyinMascotJumping ? 'pinyin-mascot--jump' : ''"
						:src="mengMascotIp"
						mode="aspectFit"
					/>
					<text class="pinyin-mascot-hint">点我停下</text>
				</view>
			</view>
		</view>
	</view>
</template>

<script>
import { getAudioNarrator } from '@/utils/audio-settings.js'
import {
	describePinyinPracticeSource,
	FALLBACK_BLEND_SYLLABLES,
	pickRandomPinyinPracticeSyllables
} from '@/services/pinyin-practice-pool-service.js'
import { getPinyinSymbolCategory, legendForTab } from '@/utils/pinyin-pep-category.js'
import { chunkHomeworkSymbols as chunkHomeworkSymbolsByWidth } from '@/utils/pinyin-homework-chunk.js'
import {
	buildHomeworkSectionViews,
	buildHomeworkDrillRows,
	autoReadSlotsFromSectionViews,
	autoReadSlotsFromDrillRows,
	autoReadSlotsFromToneBlocks
} from '@/utils/pinyin-index-tab-views.js'
import { VIP_QUOTA_LIMITS } from '@/constants/vip-quota-limits.js'
import { gateAndPrompt, VIP_FEATURE, QUOTA_KEYS } from '@/utils/vip-gate.js'
import { recordPinyinAutoReadChainComplete } from '@/utils/achievement-stats-storage.js'
import { INITIAL_SECTIONS } from '@/utils/pinyin-initial-lab/sections.js'
import { VOWEL_SECTIONS } from '@/utils/pinyin-vowel-lab/sections.js'
import { WHOLE_SECTIONS } from '@/utils/pinyin-whole-lab/sections.js'

/** 拼音页韵母块展示（乐园内为儿童向 kidTip） */
const VOWEL_SECTIONS_VIEW = VOWEL_SECTIONS.map((s) => ({
	title: s.title,
	desc: s.kidTip,
	symbols: s.symbols
}))

/** 拼音页声母块展示用说明（乐园内为儿童向 kidTip） */
const INITIAL_SECTIONS_VIEW = INITIAL_SECTIONS.map((s) => ({
	title: s.title,
	desc: s.kidTip,
	symbols: s.symbols
}))

/** 拼音页整体认读块展示（乐园内为儿童向 kidTip） */
const WHOLE_READING_SECTIONS = WHOLE_SECTIONS.map((s) => ({
	title: s.title === '第一类' ? '第一类(7个)' : '第二类(9个)',
	desc: s.kidTip,
	symbols: s.symbols
}))
import {
	playToneGridCell,
	stopLocalPinyinAudio
} from '@/utils/play-pinyin-local-audio.js'
import { buildToneRows } from '@/utils/pinyin-tone-lab/tone-rows.js'
import { TONE_META } from '@/utils/pinyin-tone-lab/constants.js'
import { playWholeLabSymbol } from '@/utils/pinyin-whole-lab/play.js'
import { speakBlendedPinyinSyllable } from '@/utils/hanzi-pinyin-blend-speak.js'
import PinyinFourLinesRow from '@/components/pinyin-four-lines-row.vue'
import MengAvatar from '@/components/meng-avatar.vue'
import MengStatusBarSpacer from '@/components/meng-status-bar-spacer.vue'
import tabMain from '@/mixins/tab-main-page.js'
import { MENG_ASSETS } from '@/utils/mengmeng-assets.js'
import { MENG_VOICE, playMengmengVoiceOnce, stopMengmengVoice } from '@/utils/mengmeng-voice.js'
import { measurePinyinScrollHeightPx } from '@/utils/pinyin-layout-compat.js'
import { isPinyinBlendTrainingEnabled } from '@/config/feature-flags.js'
import pinyinPlayScopeMixin, { PINYIN_PLAY_SCOPES } from '@/mixins/pinyin-play-scope.js'
import { STORAGE_KEYS } from '@/constants/curriculum-schema.js'

export default {
	mixins: [tabMain, pinyinPlayScopeMixin],
	pinyinPlayScope: PINYIN_PLAY_SCOPES.PINYIN_INDEX,
	components: {
		PinyinFourLinesRow,
		MengAvatar,
		MengStatusBarSpacer
	},
	data() {
		return {
			assets: MENG_ASSETS,
			mengMascotIp: MENG_ASSETS.ip.book,
			/** 拼音 Tab 首次蒙层引导 */
			showPinyinGuide: false,
			pinyinGuideStep: 0,
			// tabList: ['声母', '韵母', '整体认读', '音调', '拼读练习'],
			tabList: ['声母', '韵母', '整体认读', '音调'],
			activeTab: '声母',
			symbolMap: {
				声母: INITIAL_SECTIONS_VIEW.flatMap((s) => s.symbols),
				韵母: VOWEL_SECTIONS_VIEW.flatMap((s) => s.symbols),
				整体认读: WHOLE_READING_SECTIONS.flatMap((s) => s.symbols),
				拼读练习: FALLBACK_BLEND_SYLLABLES.slice()
			},
			drillPracticeHint: '正在从识字表抽取拼音…',
			drillPracticeLoading: false,
			narrator: 'kid',
			/** 是否正在自动连读 */
			autoReadRunning: false,
			/** 进入页面 / 切换 Tab 后是否自动开始连读 */
			autoReadPrefer: false,
			autoReadActiveSlot: null,
			/** 连读滚动位置（px），使当前行停在视区中上部而非顶格 */
			pinyinScrollTop: 0,
			_lastPinyinScrollTop: 0,
			/** 自动连读会话 id，用于丢弃过期连读步骤 */
			autoReadRunId: 0,
			vowelSections: VOWEL_SECTIONS_VIEW,
			initialSections: INITIAL_SECTIONS_VIEW,
			wholeReadingSections: WHOLE_READING_SECTIONS,
			/** scroll-view 高度（px），旧版 Android WebView 需显式高度才能滚动 */
			scrollAreaHeightPx: 0,
			/** 字母 Tab：用 fixed 模拟吸顶（兼容 Android 7 WebView，无可靠 sticky） */
			pinyinStickyPinned: false,
			pinyinStickyHeadHeightPx: 48,
			/** 未钉住时测得的左缘/宽度，钉住时原样套用，避免大小闪变 */
			pinyinStickyFixedLeftPx: 0,
			pinyinStickyFixedWidthPx: 0,
			/** 页面滚动超过该值（px）后钉住芯片栏 */
			pinyinStickyPinAtPx: 0,
			_pinyinStickyMeasureTimer: null,
			pinyinMascotReady: false,
			/** 滚动到位后再显示，避免先错位再被顶回去 */
			pinyinMascotPosReady: false,
			pinyinMascotJumping: false,
			pinyinMascotStyle: {
				left: '50%',
				top: '0px',
				transform: 'translate(-50%, -50%)'
			},
			_pinyinMascotScrollTimer: null,
			_pinyinMascotScrollEndTimer: null,
			_pinyinMascotScrollAnim: false,
			_pinyinMascotLastRowId: '',
			tabViewInitial: [],
			tabViewVowel: [],
			tabViewWhole: [],
			tabViewDrillRows: [],
			toneTabBlocksData: [],
			_slotsInitial: [],
			_slotsVowel: [],
			_slotsWhole: [],
			_slotsDrill: [],
			_slotsTone: [],
			/** 字母 Tab 预挂载，避免首次切换时整页插入 DOM 造成闪动 */
			mountedTabs: { 声母: true, 韵母: true, 整体认读: true, 音调: true },
			/** 字母 Tab 互切时短暂藏内容，等滚顶后再显示，避免错位一帧 */
			pinyinTabPending: false,
			_measureScrollTimer: null,
			_pinyinTabPendingTimer: null
		}
	},
	created() {
		this.tabViewInitial = buildHomeworkSectionViews(INITIAL_SECTIONS_VIEW, 'initial', '声母')
		this.tabViewVowel = buildHomeworkSectionViews(VOWEL_SECTIONS_VIEW, 'vowel', '韵母')
		this.tabViewWhole = buildHomeworkSectionViews(WHOLE_READING_SECTIONS, 'whole', '整体认读')
		this.tabViewDrillRows = buildHomeworkDrillRows(this.symbolMap['拼读练习'])
		this.toneTabBlocksData = [
			{
				key: 'final',
				title: '韵母',
				rows: buildToneRows(this.symbolMap['韵母'] || [], '韵母')
			},
			{
				key: 'whole',
				title: '整体认读',
				rows: buildToneRows(this.symbolMap['整体认读'] || [], '整体认读')
			}
		]
		this._slotsInitial = autoReadSlotsFromSectionViews(this.tabViewInitial)
		this._slotsVowel = autoReadSlotsFromSectionViews(this.tabViewVowel)
		this._slotsWhole = autoReadSlotsFromSectionViews(this.tabViewWhole)
		this._slotsDrill = autoReadSlotsFromDrillRows(this.tabViewDrillRows)
		this._slotsTone = autoReadSlotsFromToneBlocks(this.toneTabBlocksData)
	},
	computed: {
		toneColumnMeta() {
			return TONE_META
		},
		blendTrainingEnabled() {
			return isPinyinBlendTrainingEnabled()
		},
		/** 声母 / 韵母 / 整体认读 / 音调：不用 scroll-view，走页面滚动 */
		isLetterPinyinTab() {
			return !this.blendTrainingEnabled || this.activeTab !== '拼读练习'
		},
		/**
		 * 钉住时仅改定位几何（用未钉住时测到的 left/width），
		 * 不改 padding/边框，避免芯片大小闪变
		 */
		pinyinStickyHeadStyle() {
			if (!this.isLetterPinyinTab || !this.pinyinStickyPinned) return {}
			const top = Math.max(0, Number(this.statusBarHeight) || 0)
			const left = Math.max(0, Number(this.pinyinStickyFixedLeftPx) || 0)
			const width = Math.max(0, Number(this.pinyinStickyFixedWidthPx) || 0)
			const style = {
				position: 'fixed',
				top: `${top}px`,
				left: `${left}px`,
				zIndex: 50,
				margin: '0'
			}
			if (width > 0) style.width = `${width}px`
			return style
		},
		/** 吸顶占位略高于实测高度，避免芯片栏阴影/边框压住下方标题 */
		pinyinStickySpacerPx() {
			const h = Math.max(48, Number(this.pinyinStickyHeadHeightPx) || 0)
			return h + 12
		},
		/**
		 * 贴底固定：bottom=0，用 paddingBottom 抬起按钮避开自定义 Tab，
		 * 背景铺满到底，避免「悬在 Tab 上方」的空隙感（Android 7 用 px）
		 */
		pinyinFooterStyle() {
			try {
				const sys = uni.getSystemInfoSync()
				const winW = Number(sys.windowWidth) || 375
				const rpx = winW / 750
				const safe = Number(sys.safeAreaInsets && sys.safeAreaInsets.bottom) || 0
				/**
				 * 紧贴浮动 Tab 顶：outer 底垫约 12 + 胶囊内容约 100 ≈ 110rpx 量级；
				 * 再留 4rpx 缝。过大（118/168）会在按钮与 Tab 之间空一大截。
				 */
				/** 略高于贴底值，避免自定义 Tab 盖住底栏按钮边缘 */
				const tabBarRpx = 84
				const padBottom = Math.max(40, Math.round(tabBarRpx * rpx + safe))
				return {
					position: 'fixed',
					left: '0',
					right: '0',
					bottom: '0',
					paddingBottom: `${padBottom}px`,
					zIndex: 40
				}
			} catch (_) {
				return {
					position: 'fixed',
					left: '0',
					right: '0',
					bottom: '0',
					paddingBottom: '100px',
					zIndex: 40
				}
			}
		},
		pinyinScrollStyle() {
			const h = this.scrollAreaHeightPx
			if (h > 0) return { height: `${h}px`, flex: 'none' }
			return { flex: '1', height: '0', minHeight: '200px' }
		},
		autoReadActiveSection() {
			return this.autoReadActiveSlot?.sectionTitle || ''
		},
		pinyinGuideTitle() {
			return this.pinyinGuideStep === 0 ? '点格子听一听' : '一起读'
		},
		pinyinGuideDesc() {
			return this.pinyinGuideStep === 0
				? '点四线格上的拼音，萌萌会读给你听。'
				: '点下面的「一起读」，萌萌带着你一格一格读完。'
		},
		pinyinGuideBtnText() {
			return this.pinyinGuideStep === 0 ? '下一步' : '知道了'
		},
		/** 与页面格子一一对应（启动时已预计算） */
		autoReadSlots() {
			switch (this.activeTab) {
				case '声母':
					return this._slotsInitial
				case '韵母':
					return this._slotsVowel
				case '整体认读':
					return this._slotsWhole
				case '拼读练习':
					return this._slotsDrill
				case '音调':
					return this._slotsTone
				default:
					return []
			}
		},
		autoReadQueue() {
			return this.autoReadSlots
		},
		activeSymbols() {
			if (this.activeTab === '音调') {
				return this.autoReadQueue.map((q) => q.symbol)
			}
			return this.symbolMap[this.activeTab] || []
		},
		activeSymbolEntries() {
			const tab = this.activeTab
			const arr = this.symbolMap[tab] || []
			return arr.map((symbol) => {
				const cat = getPinyinSymbolCategory(symbol, tab)
				return { symbol, bg: cat.bg, bd: cat.bd, key: cat.key }
			})
		},
		activeLegend() {
			if (this.activeTab === '音调' || this.activeTab === '整体认读' || this.activeTab === '声母') return []
			return legendForTab(this.activeTab, this.activeSymbols)
		},
		drillPracticeHintChild() {
			const raw = String(this.drillPracticeHint || '').trim()
			if (!raw) return '点格子听读音，也可以换一批新音节'
			if (raw.length > 28) return '点格子听读音 · 不会就换一批'
			return raw
		}
	},
	onReady() {
		if (!this.isLetterPinyinTab) {
			this.scheduleMeasureScrollHeight()
		} else {
			this.scheduleMeasurePinyinSticky(40)
			this.scheduleMeasurePinyinSticky(200)
		}
	},
	onPageScroll(e) {
		if (!this.isLetterPinyinTab) {
			if (this.pinyinStickyPinned) this.pinyinStickyPinned = false
			return
		}
		const top = e && e.scrollTop
		if (top != null && !Number.isNaN(top)) {
			this._lastPinyinScrollTop = top
			this.updatePinyinStickyPin(top)
		}
		this.handlePinyinScrollMotion()
	},
	onShow() {
		this.setTabBarIndex(1)
		this.narrator = getAudioNarrator()
		if (this.blendTrainingEnabled) {
			this.refreshDrillPracticePool()
		}
		this.scheduleMeasureScrollHeight(80)
		this.scheduleMeasureScrollHeight(320)
		if (this.isLetterPinyinTab) {
			this.scheduleMeasurePinyinSticky(80)
			this.scheduleMeasurePinyinSticky(280)
		}
		this.maybeShowPinyinGuide()
		playMengmengVoiceOnce(MENG_VOICE.PINYIN_FOLLOW_START, 'meng_voice_pinyin_tab')
			.catch(() => {})
			.finally(() => {
				this.$nextTick(() => {
					this.tryAutoStartReadChain()
				})
			})
	},
	onHide() {
		stopMengmengVoice()
		this.stopAutoReadChain()
		this._pyPlay?.cancel()
		this.revealPinyinTabContent()
		if (this._pinyinStickyMeasureTimer != null) {
			clearTimeout(this._pinyinStickyMeasureTimer)
			this._pinyinStickyMeasureTimer = null
		}
	},
	watch: {
		autoReadRunning() {
			if (!this.isLetterPinyinTab) return
			this.scheduleMeasurePinyinSticky(80)
		},
		isLetterPinyinTab(v) {
			if (!v) {
				this.pinyinStickyPinned = false
				return
			}
			this.scheduleMeasurePinyinSticky(80)
			this.scheduleMeasurePinyinSticky(240)
		}
	},
	methods: {
		tabEmoji(tab) {
			const map = {
				声母: '🔤',
				韵母: '🎵',
				音调: '🎼',
				整体认读: '📖',
				拼读练习: '✨'
			}
			return map[String(tab || '')] || '📌'
		},
		/** 芯片短文案；内部 activeTab 键仍用完整名 */
		tabChipLabel(tab) {
			const t = String(tab || '')
			if (t === '整体认读') return '整体'
			return t
		},
		tabShortLabel(tab) {
			const t = String(tab || '')
			if (t === '整体认读') return '整体认读乐园'
			if (t === '拼读练习') return '练一练'
			if (t === '音调') return '声调乐园'
			if (t === '声母') return '声母乐园'
			if (t === '韵母') return '韵母乐园'
			return t
		},
		async refreshDrillPracticePool(userInitiated = false) {
			if (!this.blendTrainingEnabled) return
			if (this.drillPracticeLoading) return
			if (userInitiated) {
				const g = await gateAndPrompt(VIP_FEATURE.DRILL_UNLIMITED, {
					quotaKey: QUOTA_KEYS.DRILL_SHUFFLE,
					quotaLimit: VIP_QUOTA_LIMITS[QUOTA_KEYS.DRILL_SHUFFLE],
					quotaTitle: '今日换一批次数已用完',
					quotaMessage: '免费版每日可换 3 批拼读练习。开通会员后不限次。'
				})
				if (!g.ok) return
			}
			this.drillPracticeLoading = true
			try {
				const [symbols, hint] = await Promise.all([
					pickRandomPinyinPracticeSyllables(12),
					describePinyinPracticeSource()
				])
				if (!symbols.length) return
				this.$set(this.symbolMap, '拼读练习', symbols)
				this.tabViewDrillRows = buildHomeworkDrillRows(symbols)
				this._slotsDrill = autoReadSlotsFromDrillRows(this.tabViewDrillRows)
				this.drillPracticeHint = hint
				if (this.activeTab === '拼读练习' && this.autoReadRunning) {
					this.stopAutoReadChain()
					this.$nextTick(() => this.tryAutoStartReadChain())
				}
			} catch (e) {
				console.warn('[pinyin] refreshDrillPracticePool', e)
				this.drillPracticeHint = '抽取失败，已使用常用音节'
			} finally {
				this.drillPracticeLoading = false
			}
		},
		clearPinyinTabPendingTimer() {
			if (this._pinyinTabPendingTimer != null) {
				clearTimeout(this._pinyinTabPendingTimer)
				this._pinyinTabPendingTimer = null
			}
		},
		revealPinyinTabContent() {
			this.clearPinyinTabPendingTimer()
			this.pinyinTabPending = false
		},
		onPickTab(tab) {
			const next = String(tab || '')
			if (!next) return
			if (next === '拼读练习' && !this.blendTrainingEnabled) return
			if (next === this.activeTab) return
			if (this.autoReadRunning) {
				this.stopAutoReadChain()
			} else {
				/** 互切时只取消会话，避免每次 destroy InnerAudio 拖慢切换 */
				try {
					this._pyPlay?.cancel?.()
				} catch (_) {}
			}
			if (!this.mountedTabs[next]) {
				this.$set(this.mountedTabs, next, true)
			}
			const prevWasLetter = this.isLetterPinyinTab
			const scrollY = Number(this._lastPinyinScrollTop) || 0
			this.activeTab = next
			this.pinyinScrollTop = 0
			const nextIsLetter = this.isLetterPinyinTab
			if (next === '拼读练习') {
				this.revealPinyinTabContent()
				this.pinyinStickyPinned = false
				this._lastPinyinScrollTop = 0
				this.scheduleMeasureScrollHeight()
			} else if (prevWasLetter && nextIsLetter) {
				/**
				 * 声母/韵母等互切：保持吸顶；已在顶部则不 pageScrollTo。
				 * 若在半页，先藏内容再滚顶，避免「新 Tab + 旧滚动位置」错位感。
				 */
				if (scrollY > 8) {
					this.pinyinTabPending = true
					this._lastPinyinScrollTop = 0
					this.$nextTick(() => {
						uni.pageScrollTo({
							scrollTop: 0,
							duration: 0,
							complete: () => {
								this._pinyinTabPendingTimer = setTimeout(() => {
									this._pinyinTabPendingTimer = null
									this.revealPinyinTabContent()
								}, 16)
							},
							fail: () => this.revealPinyinTabContent()
						})
					})
				} else {
					this._lastPinyinScrollTop = 0
					this.revealPinyinTabContent()
				}
			} else {
				this.revealPinyinTabContent()
				this.pinyinStickyPinned = false
				this._lastPinyinScrollTop = 0
				uni.pageScrollTo({ scrollTop: 0, duration: 0 })
				this.scheduleMeasurePinyinSticky(60)
				this.scheduleMeasurePinyinSticky(220)
			}
			if (this.autoReadPrefer) {
				this.$nextTick(() => {
					setTimeout(() => this.tryAutoStartReadChain(), 150)
				})
			}
		},
		scheduleMeasurePinyinSticky(delayMs) {
			if (this._pinyinStickyMeasureTimer != null) {
				clearTimeout(this._pinyinStickyMeasureTimer)
			}
			this._pinyinStickyMeasureTimer = setTimeout(() => {
				this._pinyinStickyMeasureTimer = null
				this.measurePinyinStickyHead()
			}, Math.max(0, Number(delayMs) || 0))
		},
		measurePinyinStickyHead() {
			if (!this.isLetterPinyinTab) {
				this.pinyinStickyPinned = false
				this.pinyinStickyPinAtPx = 0
				return
			}
			const pinned = this.pinyinStickyPinned
			this.$nextTick(() => {
				try {
					const q = uni.createSelectorQuery().in(this)
					q.select('.pinyin-sticky-head').boundingClientRect()
					q.selectViewport().scrollOffset()
					q.exec((res) => {
						const rect = res && res[0]
						const scroll = res && res[1]
						const scrollTop =
							scroll && scroll.scrollTop != null
								? Number(scroll.scrollTop)
								: this._lastPinyinScrollTop || 0
						const status = Math.max(0, Number(this.statusBarHeight) || 0)
						if (rect && rect.height > 0) {
							this.pinyinStickyHeadHeightPx = Math.max(40, Math.round(rect.height))
							/** 未钉住：锁定阈值与钉住后要用的 left/width（与当前盒子完全一致） */
							if (!pinned) {
								this.pinyinStickyFixedLeftPx = Math.round(rect.left)
								this.pinyinStickyFixedWidthPx = Math.round(rect.width)
								this.pinyinStickyPinAtPx = Math.max(
									0,
									Math.round(rect.top + scrollTop - status)
								)
							}
						}
						this.updatePinyinStickyPin(scrollTop)
					})
				} catch (_) {
					this.updatePinyinStickyPin(this._lastPinyinScrollTop || 0)
				}
			})
		},
		updatePinyinStickyPin(scrollTop) {
			if (!this.isLetterPinyinTab) {
				if (this.pinyinStickyPinned) this.pinyinStickyPinned = false
				return
			}
			const pinAt = Number(this.pinyinStickyPinAtPx) || 0
			const top = Number(scrollTop) || 0
			/**
			 * 去掉顶部英雄后 pinAt 常≈0：Tab 芯片栏始终钉在状态栏下。
			 * 已钉住则保持，避免测高回写时反复 false/true 闪烁。
			 */
			const next = pinAt <= 0 ? true : top >= pinAt - 0.5
			if (next && !(Number(this.pinyinStickyFixedWidthPx) > 0)) {
				this.scheduleMeasurePinyinSticky(0)
				return
			}
			if (next === this.pinyinStickyPinned) return
			if (!next && this.pinyinStickyPinned && pinAt <= 0) return
			this.pinyinStickyPinned = next
		},
		tryAutoStartReadChain() {
			if (!this.autoReadPrefer || this.autoReadRunning) {
				return
			}
			if (!this.autoReadSlots.length) return
			this.startAutoReadChain()
		},
		sleep(ms) {
			return new Promise((r) => setTimeout(r, ms))
		},
		hasSeenPinyinGuide() {
			try {
				return !!uni.getStorageSync(STORAGE_KEYS.PINYIN_TAB_GUIDE_V1)
			} catch (_) {
				return false
			}
		},
		maybeShowPinyinGuide() {
			if (this.showPinyinGuide || this.hasSeenPinyinGuide()) return
			this.pinyinGuideStep = 0
			this.showPinyinGuide = true
		},
		onPinyinGuideNext() {
			if (this.pinyinGuideStep < 1) {
				this.pinyinGuideStep = 1
				return
			}
			this.showPinyinGuide = false
			try {
				uni.setStorageSync(STORAGE_KEYS.PINYIN_TAB_GUIDE_V1, Date.now())
			} catch (_) {}
		},
		async toggleAutoReadChain() {
			if (this.autoReadRunning) {
				this.stopAutoReadChain()
				uni.showToast({ title: '已停止', icon: 'none', duration: 1200 })
				return
			}
			const g = await gateAndPrompt(VIP_FEATURE.PINYIN_AUTO_READ)
			if (!g.ok) return
			this.startAutoReadChain()
		},
		startAutoReadChain(fromSlot) {
			const queue = this.autoReadSlots
			if (!queue.length) {
				uni.showToast({ title: '当前页暂无可连读内容', icon: 'none' })
				return
			}
			if (this.autoReadRunning) {
				this.stopAutoReadChain()
			}
			this.autoReadRunning = true
			this.pinyinMascotReady = true
			this.autoReadRunId += 1
			const runId = this.autoReadRunId
			const slot = fromSlot || queue[0]
			this.playSlotInChain(slot, runId)
		},
		stopAutoReadChain() {
			this.autoReadRunning = false
			this.pinyinMascotReady = false
			this.pinyinMascotPosReady = false
			this._pinyinMascotLastRowId = ''
			this.clearPinyinMascotScrollTimers()
			this.autoReadRunId += 1
			stopLocalPinyinAudio()
			this.cancelAutoReadSpeech()
			this.setAutoReadHighlight(null)
		},
		cancelAutoReadSpeech() {
			try {
				const synth =
					typeof window !== 'undefined' && window.speechSynthesis ? window.speechSynthesis : null
				if (synth && typeof synth.cancel === 'function') synth.cancel()
			} catch (_) {}
		},
		withPlayTimeout(promise, ms = 7500) {
			return Promise.race([
				promise,
				new Promise((resolve) => setTimeout(() => resolve(false), ms))
			])
		},
		clearPinyinMascotScrollTimers() {
			if (this._pinyinMascotScrollTimer != null) {
				clearTimeout(this._pinyinMascotScrollTimer)
				this._pinyinMascotScrollTimer = null
			}
			if (this._pinyinMascotScrollEndTimer != null) {
				clearTimeout(this._pinyinMascotScrollEndTimer)
				this._pinyinMascotScrollEndTimer = null
			}
			this._pinyinMascotScrollAnim = false
		},
		setAutoReadHighlight(slot) {
			this.autoReadActiveSlot = slot || null
			const rowId = slot?.scrollId || ''
			if (!rowId) {
				this.pinyinMascotPosReady = false
				this._pinyinMascotLastRowId = ''
				this.clearPinyinMascotScrollTimers()
				return
			}
			const rowChanged = this._pinyinMascotLastRowId !== rowId
			this._pinyinMascotLastRowId = rowId
			if (rowChanged) {
				this.pinyinMascotPosReady = false
				this.clearPinyinMascotScrollTimers()
				const afterScroll = () => {
					this._pinyinMascotScrollAnim = false
					this.$nextTick(() => {
						this.$nextTick(() => {
							this.updatePinyinMascotPosition(true)
						})
					})
				}
				/** 仅连读跟滚；手动点读不上滑，避免点哪页就跳 */
				if (this.autoReadRunning) {
					this._pinyinMascotScrollAnim = true
					this.$nextTick(() => {
						this.scrollAutoReadToRow(slot, afterScroll)
					})
				} else {
					afterScroll()
				}
			} else {
				this.$nextTick(() => {
					this.$nextTick(() => {
						this.updatePinyinMascotPosition(true)
					})
				})
			}
		},
		/** 连读时把当前作业行滚到视区中上部（约 36%），避免顶格盖住 logo */
		scrollAutoReadToRow(slot, onDone) {
			const anchorId = slot?.scrollId || ''
			if (!anchorId) {
				if (typeof onDone === 'function') onDone()
				return
			}
			if (this.isLetterPinyinTab) {
				this.scrollAutoReadToRowPage(anchorId, onDone)
				return
			}
			const viewH =
				this.scrollAreaHeightPx > 0 ? this.scrollAreaHeightPx : Math.floor((uni.getSystemInfoSync().windowHeight || 600) * 0.55)
			const anchorRatio = 0.36
			const desiredTop = Math.floor(viewH * anchorRatio)

			const query = uni.createSelectorQuery().in(this)
			query.select('.pinyin-scroll').scrollOffset()
			query.select('.pinyin-scroll').boundingClientRect()
			query.select(`#${anchorId}`).boundingClientRect()
			query.exec((res) => {
				const scroll = res && res[0]
				const svRect = res && res[1]
				const rowRect = res && res[2]
				if (!scroll || !svRect || !rowRect) {
					if (typeof onDone === 'function') onDone()
					return
				}
				const current = scroll.scrollTop != null ? scroll.scrollTop : this._lastPinyinScrollTop || 0
				const rowTopInView = rowRect.top - svRect.top
				const finish = () => {
					if (typeof onDone === 'function') onDone()
				}
				if (Math.abs(rowTopInView - desiredTop) < 32) {
					finish()
					return
				}
				const next = Math.max(0, Math.round(current + rowTopInView - desiredTop))
				this.applyPinyinScrollTop(next)
				this._pinyinMascotScrollEndTimer = setTimeout(() => {
					this._pinyinMascotScrollEndTimer = null
					finish()
				}, 420)
			})
		},
		/** 字母 Tab：页面级滚动定位当前行 */
		scrollAutoReadToRowPage(anchorId, onDone) {
			const finish = () => {
				if (typeof onDone === 'function') onDone()
			}
			try {
				const winH = Number(uni.getSystemInfoSync().windowHeight) || 600
				const desiredTop = Math.floor(winH * 0.36)
				const query = uni.createSelectorQuery().in(this)
				query.select(`#${anchorId}`).boundingClientRect()
				query.selectViewport().scrollOffset()
				query.exec((res) => {
					const rowRect = res && res[0]
					const viewport = res && res[1]
					if (!rowRect || !viewport) {
						finish()
						return
					}
					if (Math.abs(rowRect.top - desiredTop) < 32) {
						finish()
						return
					}
					const current = viewport.scrollTop != null ? viewport.scrollTop : this._lastPinyinScrollTop || 0
					const next = Math.max(0, Math.round(current + rowRect.top - desiredTop))
					uni.pageScrollTo({
						scrollTop: next,
						duration: 300,
						success: () => {
							this._lastPinyinScrollTop = next
							this._pinyinMascotScrollEndTimer = setTimeout(() => {
								this._pinyinMascotScrollEndTimer = null
								finish()
							}, 320)
						},
						fail: finish
					})
				})
			} catch (_) {
				finish()
			}
		},
		applyPinyinScrollTop(top) {
			const t = Math.max(0, Math.round(top))
			if (t === this.pinyinScrollTop) {
				this.pinyinScrollTop = t + 1
				this.$nextTick(() => {
					this.pinyinScrollTop = t
				})
			} else {
				this.pinyinScrollTop = t
			}
			this._lastPinyinScrollTop = t
		},
		autoReadScrollPadIdForChunk(kind, si, ri) {
			return `pyar-pad-${kind}-${si}-${ri}`
		},
		autoReadScrollPadIdForToneRow(blockKey, rowIdx) {
			return `pyar-pad-tone-${blockKey}-${rowIdx}`
		},
		onPinyinMascotTap() {
			if (!this.autoReadRunning) return
			this.stopAutoReadChain()
			uni.showToast({ title: '已停止', icon: 'none', duration: 1200 })
		},
		onPinyinScroll(e) {
			const top = e && e.detail && e.detail.scrollTop
			if (top != null && !Number.isNaN(top)) {
				this._lastPinyinScrollTop = top
			}
			this.handlePinyinScrollMotion()
		},
		handlePinyinScrollMotion() {
			if (!this.autoReadRunning || !this.pinyinMascotReady) return
			if (this._pinyinMascotScrollAnim) return
			if (this._pinyinMascotScrollTimer != null) {
				clearTimeout(this._pinyinMascotScrollTimer)
			}
			this._pinyinMascotScrollTimer = setTimeout(() => {
				this._pinyinMascotScrollTimer = null
				this.updatePinyinMascotPosition(false)
			}, 120)
		},
		updatePinyinMascotPosition(allowBounce) {
			if (!this.autoReadRunning || !this.pinyinMascotReady) return
			const slot = this.autoReadActiveSlot
			if (!slot) return
			const anchorId = slot.scrollId || ''
			if (!anchorId) return
			const colIndex = typeof slot.ci === 'number' ? slot.ci : -1
			const cellId = colIndex >= 0 && anchorId ? `${anchorId}-ci-${colIndex}` : ''
			const query = uni.createSelectorQuery().in(this)
			if (cellId) {
				query.select(`#${cellId}`).boundingClientRect()
			}
			query.selectAll(`#${anchorId} .pflr-cell:not(.pflr-cell--empty)`).boundingClientRect()
			query.select(`#${anchorId} .pflr-cell--reading`).boundingClientRect()
			query.select(`#${anchorId}`).boundingClientRect()
			query.exec((res) => {
				if (!this.autoReadRunning) return
				let ri = 0
				let cell = null
				if (cellId) {
					const byId = res && res[ri]
					ri += 1
					if (byId && byId.width > 0) cell = byId
				}
				const cellRects = res && res[ri]
				ri += 1
				if (
					!cell &&
					Array.isArray(cellRects) &&
					colIndex >= 0 &&
					colIndex < cellRects.length
				) {
					const byOrder = cellRects[colIndex]
					if (byOrder && byOrder.width > 0) cell = byOrder
				}
				const readingCell = res && res[ri]
				ri += 1
				const rowRect = res && res[ri]
				if (!cell && readingCell && readingCell.width > 0) {
					cell = readingCell
				}
				const hTarget = cell && cell.width > 0 ? cell : rowRect
				if (!hTarget || hTarget.width <= 0) return

				let winH = 667
				let safeTop = 12
				let safeBottom = winH - 24
				try {
					const sys = uni.getSystemInfoSync()
					winH = Number(sys.windowHeight) || winH
					safeTop = (Number(sys.statusBarHeight) || 0) + 12
					safeBottom = winH - 100
				} catch (_) {}

				const mascotH = 72
				const centerX = hTarget.left + hTarget.width / 2
				let topY = hTarget.top - 12
				let transform = 'translate(-50%, -100%)'
				if (topY < safeTop) {
					topY = hTarget.top + 4
					transform = 'translate(-50%, 0)'
				}
				topY = Math.max(safeTop, Math.min(topY, safeBottom - mascotH))

				this.pinyinMascotStyle = {
					left: `${centerX}px`,
					top: `${topY}px`,
					transform
				}
				this.pinyinMascotPosReady = true
				if (!allowBounce) return
				this.pinyinMascotJumping = false
				this.$nextTick(() => {
					this.pinyinMascotJumping = true
					setTimeout(() => {
						this.pinyinMascotJumping = false
					}, 520)
				})
			})
		},
		findAutoReadSlot(symbol, asNeutral) {
			const text = String(symbol || '')
			const slots = this.autoReadSlots
			return (
				slots.find((s) => s.symbol === text && !!s.asNeutral === !!asNeutral) ||
				slots.find((s) => s.symbol === text) ||
				null
			)
		},
		autoReadScrollIdForChunk(kind, si, ri, chunk) {
			return `pyar-${kind}-${si}-${ri}`
		},
		autoReadChunkActive(kind, si, ri, chunk) {
			const slot = this.autoReadActiveSlot
			if (!slot || slot.kind !== kind || slot.si !== si || slot.ri !== ri) return false
			return (chunk || []).some((sym, ci) => sym && slot.ci === ci)
		},
		autoReadHighlightCol(kind, si, ri, chunk) {
			const slot = this.autoReadActiveSlot
			if (!slot || slot.kind !== kind || slot.si !== si || slot.ri !== ri) return -1
			const ci = slot.ci
			return chunk && chunk[ci] ? ci : -1
		},
		autoReadSectionActive(si, kind) {
			const slot = this.autoReadActiveSlot
			return !!slot && slot.kind === kind && slot.si === si
		},
		autoReadScrollIdForToneRow(blockKey, rowIdx) {
			return `pyar-tone-${blockKey}-${rowIdx}`
		},
		autoReadToneRowActive(blockKey, rowIdx) {
			const slot = this.autoReadActiveSlot
			return !!slot && slot.kind === 'tone' && slot.blockKey === blockKey && slot.rowIdx === rowIdx
		},
		autoReadToneHighlightCol(blockKey, rowIdx) {
			const slot = this.autoReadActiveSlot
			if (!slot || slot.kind !== 'tone') return -1
			if (slot.blockKey !== blockKey || slot.rowIdx !== rowIdx) return -1
			return slot.ci
		},
		scheduleMeasureScrollHeight(delayMs = 0) {
			if (this._measureScrollTimer != null) {
				clearTimeout(this._measureScrollTimer)
			}
			this._measureScrollTimer = setTimeout(() => {
				this._measureScrollTimer = null
				this.measureScrollHeight()
			}, Math.max(0, Number(delayMs) || 0))
		},
		measureScrollHeight() {
			if (this.isLetterPinyinTab) return
			const apply = () => {
				try {
					const sys = uni.getSystemInfoSync()
					const winH = Number(sys.windowHeight) || Number(sys.screenHeight) || 0
					const q = uni.createSelectorQuery().in(this)
					q.select('.pinyin-scroll-wrap').boundingClientRect()
					q.select('.pinyin-footer').boundingClientRect()
					q.exec((res) => {
						const wrap = res && res[0]
						const foot = res && res[1]
						const footH = foot && foot.height > 0 ? foot.height : 72
						/** 固定底栏叠在 wrap 上，可视滚动区需扣掉底栏高度，避免末行被挡 */
						const gap = 10
						let h = 0
						if (wrap && wrap.height > 40) {
							h = Math.floor(wrap.height - footH - gap)
						} else if (wrap && wrap.top > 0 && winH > 0) {
							h = Math.floor(winH - wrap.top - footH - gap)
						}
						if (h > 80) {
							const next = Math.max(80, Math.ceil(h))
							if (next !== this.scrollAreaHeightPx) {
								this.scrollAreaHeightPx = next
							}
						} else {
							const fallback = measurePinyinScrollHeightPx(
								wrap && wrap.top > 0 ? Math.round(wrap.top) : 280,
								Math.round(footH)
							)
							if (fallback > 80 && fallback !== this.scrollAreaHeightPx) {
								this.scrollAreaHeightPx = fallback
							}
						}
					})
				} catch (_) {}
			}
			this.$nextTick(() => {
				this.$nextTick(apply)
			})
		},
		/** 作业本分行（按音节宽度防重叠，见 utils/pinyin-homework-chunk.js） */
		chunkHomeworkSymbols(symbols, options) {
			return chunkHomeworkSymbolsByWidth(symbols, options)
		},
		homeworkSheetColors(entries) {
			const arr = Array.isArray(entries) ? entries : []
			const e = arr.find((x) => x && x.symbol != null && String(x.symbol).trim()) || null
			if (!e) return { bg: '', bd: '' }
			return { bg: e.bg || '', bd: e.bd || '' }
		},
		toneRowDisplays(row) {
			return (row && row.cells ? row.cells : []).map((c) => c.display)
		},
		onHomeworkCellSpeak(payload) {
			if (!payload || payload.syllable == null || payload.syllable === '') return
			this.handleCellSpeak(String(payload.syllable), {})
		},
		onToneHomeworkCell(row, payload) {
			const idx = payload && typeof payload.index === 'number' ? payload.index : -1
			const cell = row && row.cells && idx >= 0 ? row.cells[idx] : null
			if (!cell || cell.disabled) return
			this.handleCellSpeak(cell.play, { asNeutral: cell.asNeutral })
		},
		onToneStemClick(row) {
			const play =
				String(row?.bareStem || '').trim() ||
				String(row?.stemLabel || '')
					.trim()
					.replace(/ü/g, 'v')
			if (!play) return
			this.handleCellSpeak(play, { asNeutral: true })
		},
		handleCellSpeak(symbol, opts = {}) {
			const text = String(symbol || '').trim()
			if (!text) return
			/** 抑制同格连点 / 双 tap 叠播重音；换音节仍可立即打断 */
			const speakKey = `${text}|${opts.asNeutral ? 1 : 0}`
			const now = Date.now()
			if (
				this._lastCellSpeakKey === speakKey &&
				now - (this._lastCellSpeakAt || 0) < 280
			) {
				return
			}
			this._lastCellSpeakKey = speakKey
			this._lastCellSpeakAt = now
			const slot =
				this.findAutoReadSlot(text, opts.asNeutral) ||
				this.buildPlaySlotFromClick(text, opts)
			if (this.autoReadRunning) {
				this.autoReadRunId += 1
				const runId = this.autoReadRunId
				if (slot) {
					this.playSlotInChain(slot, runId)
				}
				return
			}
			this.cancelAutoReadSpeech()
			void this._pyPlay
				.run(async ({ isCancelled }) => {
					await this.speakSymbolOnce(text, opts, slot, isCancelled)
					return true
				})
				.catch((e) => {
					console.warn('[pinyin] cell speak', text, e)
				})
		},
		buildPlaySlotFromClick(symbol, opts) {
			const text = String(symbol || '').trim()
			if (!text) return null
			return {
				kind: 'click',
				symbol: text,
				asNeutral: !!opts.asNeutral,
				slotKey: `click|${text}|${opts.asNeutral ? 1 : 0}`,
				scrollId: '',
				sectionTitle: ''
			}
		},
		toneHeadCellStyle(meta) {
			const c = meta && meta.color ? meta.color : '#5b9bd5'
			return {
				borderColor: c + '55',
				backgroundColor: c + '14'
			}
		},
		entriesForSymbols(symbols) {
			const tab = this.activeTab
			return (symbols || []).map((symbol) => {
				if (symbol == null || !String(symbol).trim()) return null
				const cat = getPinyinSymbolCategory(symbol, tab)
				return { symbol, bg: cat.bg, bd: cat.bd, key: cat.key }
			})
		},
		entriesForWholeReading(symbols) {
			const tab = '整体认读'
			return (symbols || []).map((symbol) => {
				if (symbol == null || !String(symbol).trim()) return null
				const cat = getPinyinSymbolCategory(symbol, tab)
				return { symbol, bg: cat.bg, bd: cat.bd, key: cat.key }
			})
		},
		entriesForInitial(symbols) {
			const tab = '声母'
			return (symbols || []).map((symbol) => {
				if (symbol == null || !String(symbol).trim()) return null
				const cat = getPinyinSymbolCategory(symbol, tab)
				return { symbol, bg: cat.bg, bd: cat.bd, key: cat.key }
			})
		},
		async playReferenceSymbol(symbol, opts = {}) {
			const text = String(symbol || '').trim()
			if (!text) return false
			const narrator = this.narrator
			const asNeutral = !!(opts && opts.asNeutral)
			const isCancelled = opts.isCancelled
			const playTask = async () => {
				if (typeof isCancelled === 'function' && isCancelled()) return false
				if (this.activeTab === '音调') {
					return playToneGridCell(text, { asNeutral, narrator, isCancelled })
				}
				if (this.activeTab === '整体认读') {
					return playWholeLabSymbol(text, { isCancelled })
				}
				const blend = this.blendTrainingEnabled && this.activeTab === '拼读练习'
				const useTone1Fb = this.activeTab === '声母' || this.activeTab === '韵母'
				return speakBlendedPinyinSyllable(text, {
					narrator,
					useTone1Fb,
					blend,
					/** 仅点读缺文件时提示；连点取消由 speakBlended 内跳过 Toast */
					showFailToast: !this.autoReadRunning,
					isCancelled
				})
			}
			const ok = await this.withPlayTimeout(playTask(), 7500)
			/** 已被新点读取消时勿再 stop，避免掐掉下一音 */
			if (!ok && !(typeof isCancelled === 'function' && isCancelled())) {
				stopLocalPinyinAudio()
				this.cancelAutoReadSpeech()
			}
			return !!ok
		},
		async speakSymbolOnce(symbol, opts, slotHint, isCancelled) {
			const text = String(symbol || '').trim()
			if (!text) return
			const cancelled =
				typeof isCancelled === 'function' ? isCancelled : () => false
			const slot = slotHint || this.findAutoReadSlot(text, opts?.asNeutral)
			if (slot?.scrollId) {
				this.setAutoReadHighlight(slot)
			}
			await this.playReferenceSymbol(text, { ...opts, isCancelled: cancelled })
			if (cancelled()) return
			if (!this.autoReadRunning) {
				await this.sleep(480)
				if (cancelled()) return
				if (!this.autoReadRunning) {
					this.setAutoReadHighlight(null)
				}
			}
		},
		async playSlotInChain(slot, runId) {
			if (!this.autoReadRunning || runId !== this.autoReadRunId || !slot) return

			const text = String(slot.symbol || '').trim()
			if (!text) {
				this.advanceAutoReadChain(slot, runId)
				return
			}
			const opts = { asNeutral: !!slot.asNeutral }
			if (slot.scrollId) {
				this.setAutoReadHighlight(slot)
			}

			const t0 = Date.now()
			const blend = this.blendTrainingEnabled && this.activeTab === '拼读练习'
			const ok = await this._pyPlay.run(
				({ isCancelled }) =>
					this.playReferenceSymbol(text, { ...opts, isCancelled }),
				{ when: () => !this.autoReadRunning || runId !== this.autoReadRunId }
			)
			if (!this.autoReadRunning || runId !== this.autoReadRunId) return

			let delayMs = 380
			if (blend && ok) {
				delayMs = Math.max(520, Date.now() - t0 + 280)
			} else if (ok) {
				delayMs = 520
			} else {
				delayMs = 320
			}
			await this.sleep(delayMs)

			if (!this.autoReadRunning || runId !== this.autoReadRunId) return
			this.advanceAutoReadChain(slot, runId)
		},
		advanceAutoReadChain(currentSlot, runId) {
			if (!this.autoReadRunning || runId !== this.autoReadRunId) return
			const queue = this.autoReadSlots
			const idx = currentSlot
				? queue.findIndex((q) => q.slotKey === currentSlot.slotKey)
				: -1
			const nextSlot = idx >= 0 && idx < queue.length - 1 ? queue[idx + 1] : null
			if (nextSlot) {
				this.playSlotInChain(nextSlot, runId)
			} else {
				this.autoReadRunning = false
				this.pinyinMascotReady = false
				this.pinyinMascotPosReady = false
				this.setAutoReadHighlight(null)
				recordPinyinAutoReadChainComplete()
				uni.showToast({ title: '读完啦，真棒！', icon: 'none', duration: 1800 })
			}
		},
		goDrill() {
			uni.navigateTo({ url: '/pages/pinyin/drill' })
		}
	}
}
</script>

<style scoped>
.pinyin-page {
	min-height: 100%;
	min-height: 100vh;
	height: 100%;
	height: 100vh;
	max-height: 100vh;
	display: flex;
	flex-direction: column;
	box-sizing: border-box;
	overflow: hidden;
	overflow-x: hidden;
	width: 100%;
	max-width: 100%;
}

/*
 * 盖过 .tab-page-shell 的 padding-bottom:32，为固定「闯关/一起读」+ 自定义 Tab 留空
 * （音调行更高，底栏曾挡住末行约一半）
 */
.pinyin-page.tab-page-shell {
	padding-bottom: calc(320rpx + constant(safe-area-inset-bottom));
	padding-bottom: calc(320rpx + env(safe-area-inset-bottom));
}

/* 字母 Tab：整页纵向滚动；禁止横向溢出（负 margin 曾导致左右滑） */
.pinyin-page--letters {
	height: auto;
	max-height: none;
	overflow-x: hidden;
	overflow-y: visible;
	max-width: 100%;
}

.pinyin-page--letters > .tab-dock-overlap.pinyin-dock,
.pinyin-page--letters .pinyin-dock-panel {
	flex: none;
	min-height: auto;
	overflow-x: hidden;
	overflow-y: visible;
	max-width: 100%;
	box-sizing: border-box;
}

.pinyin-scroll-wrap--letters {
	flex: none;
	overflow-x: hidden;
	overflow-y: visible;
	min-height: auto;
	max-width: 100%;
	box-sizing: border-box;
}

/* Tab 芯片：滚动后 fixed 悬停（不用 sticky，兼容 Android 7 WebView） */
.pinyin-sticky-spacer {
	flex-shrink: 0;
	width: 100%;
	pointer-events: none;
}

.pinyin-sticky-head {
	flex-shrink: 0;
	position: relative;
	z-index: 20;
	box-sizing: border-box;
}

/*
 * 钉住 / 未钉视觉与盒模型完全一致（边框阴影始终在），
 * 钉住只靠内联 position/left/width/top，禁止再改 padding/border
 */
.pinyin-page--letters .pinyin-sticky-head {
	/* 不再用负 margin 撑出面板，避免整页可左右滑 */
	margin: 0;
	padding: 4rpx 0 10rpx;
	width: 100%;
	max-width: 100%;
	background: var(--meng-glass-bg, rgba(255, 252, 248, 0.96));
	border-bottom: 2rpx solid rgba(232, 213, 200, 0.65);
	box-shadow: 0 8rpx 20rpx rgba(44, 36, 25, 0.06);
	box-sizing: border-box;
}

.pinyin-body {
	width: 100%;
	box-sizing: border-box;
}

.pinyin-page--letters .pinyin-content {
	/* 与吸顶芯片栏再留一缝，避免第一节标题贴边被挡 */
	padding-top: 8rpx;
}

.pinyin-content--pending {
	opacity: 0;
	pointer-events: none;
}

.pinyin-page .tab-dock-overlap {
	width: 100%;
}

.pinyin-page .pinyin-dock-panel {
	padding: 12rpx 22rpx 6rpx;
	margin: 0;
	border-radius: 24rpx 24rpx 0 0;
}

.pinyin-page > .tab-dock-overlap.pinyin-dock {
	flex: 1;
	min-height: 0;
	display: flex;
	flex-direction: column;
}

.pinyin-page--letters > .tab-dock-overlap.pinyin-dock {
	overflow-x: hidden;
	overflow-y: visible;
}

.pinyin-dock {
	flex: 1;
	min-height: 0;
	display: flex;
	flex-direction: column;
	width: 100%;
	max-width: 100%;
	box-sizing: border-box;
}

.pinyin-dock-panel {
	flex: 1;
	min-height: 0;
	display: flex;
	flex-direction: column;
	max-width: 100%;
	box-sizing: border-box;
}

.pinyin-page--letters .pinyin-dock-panel {
	overflow-x: hidden;
	overflow-y: visible;
}

.pinyin-tab-scroll {
	width: 100%;
	flex-shrink: 0;
	margin-bottom: 14rpx;
}

.pinyin-tab-row {
	display: flex;
	flex-direction: row;
	white-space: nowrap;
	padding: 6rpx 4rpx;
}

.pinyin-tab-chip {
	display: inline-flex;
	flex-direction: row;
	flex-wrap: nowrap;
	align-items: center;
	min-height: 72rpx;
	padding: 14rpx 28rpx;
	margin-right: 14rpx;
	border-radius: 999rpx;
	background: rgba(255, 240, 248, 0.92);
	border: 3rpx solid rgba(255, 180, 200, 0.28);
	white-space: nowrap;
}

.pinyin-tab-chip--on {
	background: #ffd4f0;
	border-color: var(--meng-chip-active-border);
	box-shadow: 0 8rpx 20rpx rgba(255, 120, 160, 0.22);
	transform: scale(1.02);
}

.pinyin-tab-chip-emoji {
	flex-shrink: 0;
	font-size: 28rpx;
	line-height: 1;
	white-space: nowrap;
}

.pinyin-tab-chip-text {
	flex-shrink: 0;
	font-size: 28rpx;
	color: var(--meng-text-secondary);
	font-weight: 600;
	white-space: nowrap;
}

.pinyin-tab-chip--on .pinyin-tab-chip-text {
	color: #c44d6a;
	font-weight: 800;
}

.pinyin-guide-mask {
	position: fixed;
	left: 0;
	right: 0;
	top: 0;
	bottom: 0;
	z-index: 10050;
	display: flex;
	align-items: center;
	justify-content: center;
	padding: 48rpx;
	box-sizing: border-box;
	background: rgba(40, 28, 24, 0.48);
}

.pinyin-guide-card {
	width: 100%;
	max-width: 560rpx;
	padding: 36rpx 32rpx 28rpx;
	border-radius: 28rpx;
	background: #fffdf9;
	box-shadow: 0 16rpx 40rpx rgba(44, 36, 25, 0.18);
	box-sizing: border-box;
}

.pinyin-guide-title {
	display: block;
	font-size: 36rpx;
	font-weight: 800;
	color: var(--meng-text, #2c2419);
	margin-bottom: 12rpx;
}

.pinyin-guide-desc {
	display: block;
	font-size: 28rpx;
	color: var(--meng-text-secondary, #6d5e52);
	line-height: 1.5;
	margin-bottom: 28rpx;
}

.pinyin-guide-btn {
	display: flex;
	align-items: center;
	justify-content: center;
	min-height: 80rpx;
	border-radius: 999rpx;
	background: #ffd060;
	box-shadow: 0 6rpx 14rpx rgba(44, 36, 25, 0.1);
}

.pinyin-guide-btn:active {
	opacity: 0.92;
	transform: scale(0.98);
}

.pinyin-guide-btn-txt {
	font-size: 30rpx;
	font-weight: 800;
	color: #fff;
}

.pinyin-auto-pill {
	flex: 1;
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: center;
	min-height: 80rpx;
	padding: 16rpx 24rpx;
	border-radius: 999rpx;
	background: #fff;
	border: 3rpx solid rgba(200, 191, 176, 0.55);
	box-shadow: 0 6rpx 14rpx rgba(44, 36, 25, 0.06);
}

.pinyin-auto-pill--on {
	background: linear-gradient(135deg, #ffe8f4 0%, #ffd4f0 100%);
	border-color: #ff8aab;
	box-shadow: 0 8rpx 18rpx rgba(255, 120, 160, 0.18);
}

.pinyin-auto-pill-emoji {
	font-size: 32rpx;
	line-height: 1;
}

.pinyin-auto-pill-text {
	font-size: 28rpx;
	font-weight: 700;
	color: #5c554c;
}

.pinyin-auto-pill--on .pinyin-auto-pill-text {
	color: #c44d6a;
}

.pinyin-scroll-wrap {
	flex: 1;
	min-height: 0;
	width: 100%;
	overflow: hidden;
	display: flex;
	flex-direction: column;
	/* 底栏为 fixed，留白改由 measureScrollHeight 扣高 + .pinyin-content 底 padding */
	padding-bottom: 0;
	box-sizing: border-box;
}

/* 全页最上层浮动层（fixed），logo 不被 glass / scroll 裁切 */
.pinyin-mascot-layer {
	position: fixed;
	left: 0;
	top: 0;
	right: 0;
	bottom: 0;
	z-index: 9999;
	pointer-events: none;
	overflow: visible;
}

.pinyin-content {
	/* 字母 Tab 整页滚动时，末行需完全滚过固定底栏（含边线） */
	padding-bottom: calc(160rpx + constant(safe-area-inset-bottom));
	padding-bottom: calc(160rpx + env(safe-area-inset-bottom));
	box-sizing: border-box;
}

.pinyin-tab-panel {
	width: 100%;
	box-sizing: border-box;
}

/* 音调行含 stem+四声，比声母格更高；再多垫一点避免底栏边线仍压住末行 */
.pinyin-tab-panel--tone {
	padding-bottom: calc(160rpx + constant(safe-area-inset-bottom));
	padding-bottom: calc(160rpx + env(safe-area-inset-bottom));
}

/* 拼音页放大四线格，便于 3–9 岁点读（触控目标 ≥ 88rpx） */
.pinyin-content :deep(.pflr--grid) {
	--pfl-cell-h: 116rpx;
}

.pinyin-content :deep(.pflr--tone) {
	--pfl-cell-h: 116rpx;
}

.pinyin-footer {
	/* position/left/right/bottom/paddingBottom/zIndex 由 pinyinFooterStyle 内联 */
	padding-top: 6rpx;
	padding-left: 28rpx;
	padding-right: 28rpx;
	box-sizing: border-box;
	background: rgba(255, 252, 248, 0.98);
	border-top: 2rpx solid var(--meng-border);
	/* #ifdef H5 */
	backdrop-filter: blur(12px);
	/* #endif */
}

.pinyin-quick-row {
	display: flex;
	flex-direction: row;
}

.pinyin-quick-row .pinyin-quick-btn + .pinyin-quick-btn {
	margin-left: 12rpx;
}

.pinyin-quick-btn {
	flex: 1;
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: center;
	gap: 8rpx;
	min-height: 72rpx;
	padding: 12rpx 14rpx;
	border-radius: 999rpx;
	box-shadow: 0 6rpx 16rpx rgba(44, 36, 25, 0.08);
}

.pinyin-quick-btn:active {
	transform: scale(0.98);
	opacity: 0.92;
}

.pinyin-quick-btn--drill {
	background: #7fd49a;
}

.pinyin-quick-btn--autoread {
	background: var(--meng-accent-solid);
}

.pinyin-quick-btn--autoread-on {
	background: #6b7d8c;
}

.pinyin-quick-btn--stop {
	background: #ff6b9d;
}

.pinyin-quick-btn--disabled {
	opacity: 0.45;
	pointer-events: none;
}

.pinyin-quick-emoji {
	font-size: 28rpx;
	line-height: 1;
}

.pinyin-quick-label {
	font-size: 28rpx;
	font-weight: 800;
	color: #fff;
	line-height: 1;
}

.pinyin-parent-link {
	margin-top: 12rpx;
	padding: 10rpx 8rpx 4rpx;
	text-align: center;
}

.pinyin-parent-link-text {
	font-size: 22rpx;
	color: #9a9088;
	text-decoration: underline;
}

.pinyin-mascot-wrap {
	position: fixed;
	z-index: 10000;
	display: flex;
	flex-direction: column;
	align-items: center;
	pointer-events: none;
	opacity: 0;
	visibility: hidden;
	overflow: visible;
}

.pinyin-mascot-wrap--settled {
	opacity: 1;
	visibility: visible;
	transition: opacity 0.2s ease;
}

.pinyin-mascot-hit {
	display: flex;
	flex-direction: column;
	align-items: center;
	pointer-events: auto;
}

.pinyin-mascot {
	width: 112rpx;
	height: 112rpx;
	filter: drop-shadow(0 10rpx 20rpx rgba(196, 77, 106, 0.32));
}

.pinyin-mascot-hint {
	margin-top: 6rpx;
	padding: 10rpx 20rpx;
	font-size: 24rpx;
	font-weight: 800;
	color: #fff;
	background: rgba(196, 77, 106, 0.92);
	border-radius: 999rpx;
	line-height: 1.3;
	white-space: nowrap;
	box-shadow: 0 6rpx 14rpx rgba(196, 77, 106, 0.25);
}

.pinyin-mascot-hit:active .pinyin-mascot-hint {
	opacity: 0.88;
}

.pinyin-mascot--jump {
	animation: pinyin-mascot-bounce 0.52s ease;
}

@keyframes pinyin-mascot-bounce {
	0% {
		transform: translateY(0) scale(1);
	}
	38% {
		transform: translateY(-20rpx) scale(1.08);
	}
	68% {
		transform: translateY(6rpx) scale(0.96);
	}
	100% {
		transform: translateY(0) scale(1);
	}
}

.pinyin-chunk-anchor {
	width: 100%;
	box-sizing: border-box;
}

.pinyin-mascot-scroll-pad {
	width: 100%;
	height: 8rpx;
	flex-shrink: 0;
	pointer-events: none;
}

.tone-data-row.pinyin-chunk-anchor {
	flex-direction: column;
	align-items: stretch;
}
.pinyin-scroll {
	width: 100%;
	flex: 1;
	min-height: 0;
	box-sizing: border-box;
}

.follow-read-check {
	display: flex;
	flex-direction: row;
	align-items: center;
	flex: 1;
	min-width: 0;
}

.fr-debug-play-standalone {
	margin: 8rpx 8rpx 4rpx;
	padding: 14rpx 18rpx;
	border-radius: 16rpx;
	background: rgba(80, 120, 200, 0.1);
	border: 1rpx dashed rgba(80, 120, 200, 0.4);
}

.fr-debug-play-standalone-text {
	font-size: 24rpx;
	color: #4a6a9a;
	text-align: center;
	display: block;
}

.fr-debug-play-standalone--link {
	border-color: rgba(232, 120, 48, 0.45);
	background: rgba(240, 160, 96, 0.08);
}

.fr-debug-play-standalone--link .fr-debug-play-standalone-text {
	color: #8b4518;
}

.check-icon {
	width: 36rpx;
	height: 36rpx;
	border-radius: 8rpx;
	border: 2rpx solid #c8bfb0;
	background: #fff;
	display: flex;
	align-items: center;
	justify-content: center;
	box-sizing: border-box;
}

.check-icon--on {
	background: #ffd4f0;
	border-color: #ff8aab;
}

.check-mark {
	font-size: 22rpx;
	color: #c44d6a;
	font-weight: 800;
	line-height: 1;
}

.follow-read-label {
	font-size: 24rpx;
	color: var(--meng-text, #2c2419);
}

.auto-read-btn {
	flex-shrink: 0;
	margin: 0;
	padding: 0 28rpx;
	height: 64rpx;
	line-height: 64rpx;
	font-size: 24rpx;
	font-weight: 700;
	color: #fff;
	background: var(--meng-accent-solid);
	border: none;
	border-radius: 999rpx;
	box-shadow: 0 8rpx 20rpx var(--meng-shadow-warm);
}

.auto-read-btn--on {
	background: #6b7d8c;
	box-shadow: 0 6rpx 16rpx rgba(80, 90, 100, 0.25);
}

.auto-read-btn[disabled] {
	opacity: 0.55;
}
.legend {
	flex-shrink: 0;
	margin-bottom: 14rpx;
	padding: 16rpx 12rpx;
	background: var(--meng-banner-soft);
	border-radius: 20rpx;
	border: 3rpx solid var(--meng-border-warm);
}
.legend-title {
	display: block;
	font-size: 26rpx;
	font-weight: 700;
	color: #6b6560;
	margin-bottom: 12rpx;
}
.legend-row {
	display: flex;
	flex-direction: row;
	flex-wrap: wrap;
}
.legend-chip {
	margin-right: 12rpx;
	margin-bottom: 10rpx;
	padding: 10rpx 16rpx;
	border-radius: 999rpx;
	border-width: 2rpx;
	border-style: solid;
	box-sizing: border-box;
}
.legend-chip-text {
	font-size: 24rpx;
	color: #3e3830;
	line-height: 1.35;
	font-weight: 600;
}
.drill-practice-bar {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: space-between;
	margin-bottom: 18rpx;
	padding: 18rpx 18rpx;
	border-radius: 20rpx;
	background: var(--meng-banner-soft);
	border: 3rpx solid var(--meng-border-warm);
	box-sizing: border-box;
}

.drill-practice-hint {
	flex: 1;
	min-width: 0;
	font-size: 26rpx;
	font-weight: 600;
	color: var(--meng-text-secondary, #6d5e52);
	line-height: 1.45;
}

.drill-practice-shuffle {
	flex-shrink: 0;
	display: flex;
	flex-direction: row;
	align-items: center;
	min-height: 72rpx;
	padding: 14rpx 26rpx;
	border-radius: 999rpx;
	background: var(--meng-accent-solid);
	box-shadow: 0 8rpx 18rpx rgba(255, 120, 160, 0.22);
}

.drill-practice-shuffle--busy {
	opacity: 0.65;
}

.drill-practice-shuffle-emoji {
	font-size: 28rpx;
	line-height: 1;
}

.drill-practice-shuffle-text {
	font-size: 28rpx;
	font-weight: 700;
	color: #fff;
}

.pinyin-homework-wrap--drill-one {
	justify-content: flex-start;
}

.pinyin-homework-wrap--drill-one :deep(.pflr) {
	width: 100%;
	max-width: none;
}

.pinyin-content :deep(.pflr-sheet) {
	width: 100%;
}

.pinyin-homework-strip {
	width: 100%;
}

/* 截断见全局 pinyin-layout-compat.css（含 Android 5 回退） */

.vowel-block {
	margin-bottom: 28rpx;
}
.vowel-block:last-of-type {
	margin-bottom: 16rpx;
}
.vowel-block-title {
	display: block;
	font-size: 30rpx;
	font-weight: 800;
	color: var(--meng-text);
	margin-bottom: 14rpx;
	padding: 8rpx 0 8rpx 16rpx;
	border-left: 8rpx solid var(--meng-accent-solid);
}
.tone-wrap {
	margin-bottom: 0;
}

.tone-header-row {
	display: flex;
	flex-direction: row;
	align-items: stretch;
	width: 100%;
	box-sizing: border-box;
	margin-bottom: 12rpx;
	padding: 0 2rpx;
	gap: 8rpx;
}

.tone-head-cell {
	flex: 1;
	min-width: 0;
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	text-align: center;
	padding: 12rpx 6rpx;
	margin-left: 0;
	border-radius: 18rpx;
	border-width: 3rpx;
	border-style: solid;
	box-sizing: border-box;
}

.tone-head-symbol {
	font-size: 36rpx;
	font-weight: 800;
	line-height: 1.1;
}

.tone-head-label {
	margin-top: 4rpx;
	font-size: 24rpx;
	font-weight: 800;
	line-height: 1.2;
}

.tone-data-row {
	display: block;
	width: 100%;
	margin-bottom: 20rpx;
	box-sizing: border-box;
}

.tone-data-row:last-child {
	margin-bottom: 0;
}

.tone-data-row-inner {
	display: flex;
	flex-direction: column;
	align-items: stretch;
	width: 100%;
	gap: 12rpx;
}

.tone-stem-row {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: flex-start;
	gap: 12rpx;
	padding: 0 4rpx;
}

.tone-stem-chip {
	flex-shrink: 0;
	min-width: 160rpx;
	max-width: 46%;
	display: flex;
	align-items: center;
	justify-content: center;
	padding: 10rpx 12rpx;
	border-radius: 18rpx;
	border-width: 3rpx;
	border-style: solid;
	box-sizing: border-box;
	box-shadow: 0 6rpx 14rpx rgba(44, 36, 25, 0.06);
}

.tone-stem-pflr {
	width: 100%;
	min-width: 0;
}

.tone-pflr-wrap {
	width: 100%;
	min-width: 0;
}

/* 四声同一行：列底色染在 cell 上 */
.tone-pflr-wrap :deep(.pflr-cols .pflr-cell:nth-child(1)) {
	background: rgba(91, 155, 213, 0.1);
}

.tone-pflr-wrap :deep(.pflr-cols .pflr-cell:nth-child(2)) {
	background: rgba(112, 173, 71, 0.1);
}

.tone-pflr-wrap :deep(.pflr-cols .pflr-cell:nth-child(3)) {
	background: rgba(255, 192, 0, 0.12);
}

.tone-pflr-wrap :deep(.pflr-cols .pflr-cell:nth-child(4)) {
	background: rgba(237, 125, 49, 0.1);
}

.tone-pflr-wrap :deep(.pflr-glyph--tone) {
	color: #1e3a4c;
}

/* 点读只变字色，保持原方案 */
.pinyin-tab-panel--tone :deep(.pflr-cell--reading) {
	background-color: transparent;
	box-shadow: none;
}

.pinyin-tab-panel--tone :deep(.pflr-cell--reading .pflr-glyph),
.pinyin-tab-panel--tone :deep(.pflr-cell--reading .pflr-glyph--tone) {
	color: #c44d6a;
}

.tone-data-row--reading .tone-stem-chip {
	box-shadow: none;
}
/* 作业本式：整块共用一行四线三格 */
.pinyin-homework-strip {
	width: 100%;
	box-sizing: border-box;
}
.pinyin-homework-strip .pinyin-homework-wrap + .pinyin-homework-wrap {
	margin-top: 6rpx;
}

.pinyin-homework-wrap {
	width: 100%;
	box-sizing: border-box;
	margin: 0 0 10rpx;
	padding: 0;
	background: transparent;
	border: none;
	box-shadow: none;
}

.vowel-block--reading .vowel-block-title {
	color: #c44d6a;
	font-weight: 700;
}

</style>
