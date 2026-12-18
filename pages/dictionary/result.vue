<!--
  @file result.vue
  @layer L1 表现层
  @description 路由页面源文件：result.vue
  @software 萌萌识字移动应用软件 V1.0
  @copyright Copyright (c) 2026 陶流昌. All Rights Reserved.
-->
<template>
	<view class="page">
		<!-- 顶区背景向下延伸，导航浮在上方（仿微信小程序自定义顶栏） -->
		<view class="page-header-bg" :style="headerBgStyle">
			<image class="page-header-bg-img" src="/static/mengmeng/hero-bg.png" mode="aspectFill" />
			<view class="page-header-bg-fade" />
		</view>

		<meng-page-nav :title="navTitle" class="result-nav" @back="goBack">
			<template #right>
				<view class="nav-right" @click="speakCurrentPinyin">
					<text class="nav-right-icon">🔊</text>
				</view>
			</template>
		</meng-page-nav>

		<scroll-view scroll-y class="page-scroll">
			<!-- Hero：拼音 + 喇叭 + 田字格（一字一焦点） -->
			<view class="hero-section">
				<view class="hero-tianzi-unified">
					<view class="tianzi-pinyin-block">
						<view class="tianzi-pinyin-edge" @click.stop="speakCurrentPinyin">
							<pinyin-four-lines-row
								v-if="pinyinRowSyllables.length"
								class="pinyin-edge-full"
								:syllables="pinyinRowSyllables"
								size="grid"
								:auto-wrap="true"
								:flex-by-width="true"
								:cell-height-rpx="116"
								font-class="font-pinyin-step"
								:highlight-column-index="pinyinHighlightCol"
							/>
							<text v-else class="pinyin-edge-plain font-pinyin-step">{{ pinyinPlain }}</text>
						</view>
						<view
							class="tianzi-speak-btn"
							:class="{ 'tianzi-speak-btn--playing': dictPinyinPlaying }"
							role="button"
							aria-label="听读音"
							@click.stop="speakCurrentPinyin"
						>
							<image
								v-if="showLabaImg"
								:key="'laba-' + labaImgSrcIndex"
								class="tianzi-speak-img"
								:src="labaImgSrc"
								mode="aspectFit"
								:show-menu-by-longpress="false"
								@error="onLabaImgError"
							/>
							<image
								v-else
								class="tianzi-speak-img tianzi-speak-img--fallback"
								:src="labaFallbackIconSrc"
								mode="aspectFit"
							/>
						</view>
					</view>
					<view class="hero-tianzi-body">
						<hanzi-stroke-player
							ref="strokePlayer"
							canvas-id="result-stroke-box"
							:char="displayHanzi"
							:display-pinyin="pinyinSpeakFallback"
							:narrator="narrator"
							:length="tianziLength"
							:show-play-fab="false"
							:stroke-audio-enabled="true"
							:hide-stroke-hint="true"
							@animating-change="onStrokeAnimatingChange"
							@click-canvas="speakCurrentPinyin"
						/>
					</view>
				</view>
			</view>

			<!-- 属性条：仅部首 + 笔顺（结构/笔画数对儿童低价值） -->
			<view class="meta-strip">
				<view class="meta-cell">
					<text class="meta-cell-k">部首</text>
					<text class="meta-cell-v">{{ radicalDisplay }}</text>
				</view>
				<view class="meta-cell meta-cell--tap" @click.stop="toggleStrokePlayer">
					<text class="meta-cell-k">笔顺</text>
					<text class="meta-cell-v meta-cell-v--action">{{
						resultStrokeAnimating ? '暂停' : '动画'
					}}</text>
				</view>
			</view>

			<view v-if="hasStrokeAnalysis" class="info-card info-stroke">
				<text class="info-card-title">{{ strokeAnalysisTitle }}</text>
				<text v-if="ext.strokeShapes" class="stroke-analysis-glyphs">{{ ext.strokeShapes }}</text>
				<text v-if="ext.strokeNames" class="stroke-analysis-names">{{ ext.strokeNames }}</text>
			</view>

			<view v-if="ext.explainText || metaFootLine" class="info-card info-explain">
				<text class="info-card-title">释义</text>
				<text v-if="metaFootLine" class="info-meta-foot">{{ metaFootLine }}</text>
				<text v-if="ext.explainText" class="info-body">{{ ext.explainText }}</text>
			</view>

			<view v-if="wordsList.length" class="info-card info-words" id="result-words-block">
				<text class="info-card-title">组词</text>
				<view class="words-wrap">
					<text
						v-for="(w, idx) in wordsList"
						:key="`${w}-${idx}`"
						class="word-chip"
						:class="{ 'word-chip--playing': playingWord === w }"
						@click="speakWordChip(w)"
						>{{ w }}</text
					>
				</view>
			</view>

			<!-- 继续学 -->
			<view v-if="sameLesson.length || similarChars.length" class="reco-section">
				<view class="reco-head">
					<text class="reco-title">继续学</text>
					<view class="reco-tabs">
						<view
							v-if="sameLesson.length"
							class="reco-tab"
							:class="{ 'reco-tab--on': recoTab === 'same' }"
							@click="recoTab = 'same'"
						>
							<text>同课</text>
						</view>
						<view
							v-if="similarChars.length"
							class="reco-tab"
							:class="{ 'reco-tab--on': recoTab === 'sim' }"
							@click="recoTab = 'sim'"
						>
							<text>相近</text>
						</view>
					</view>
				</view>
				<scroll-view scroll-x class="reco-scroll" :show-scrollbar="false" enable-flex>
					<view class="reco-scroll-inner">
						<view
							v-for="ch in recoVisibleChars"
							:key="recoTab + '-' + ch"
							class="reco-card"
							:class="recoTab === 'same' ? 'reco-card-same' : 'reco-card-sim'"
							@click="onPickRecoChar(ch)"
						>
							<text class="reco-char">{{ ch }}</text>
							<text class="reco-tag" :class="{ 'reco-tag-sim': recoTab === 'sim' }">{{
								recoTab === 'same' ? '同课' : '相近'
							}}</text>
						</view>
					</view>
				</scroll-view>
			</view>

			<view class="bottom-spacer" />
		</scroll-view>

		<view class="bottom-bar" :style="bottomBarStyle">
			<button class="bar-btn bar-write" @click="goWritePractice">书写练习</button>
			<view class="bar-secondary">
				<button class="bar-link bar-link--leaf" @click="markLearned">加入已学</button>
				<button class="bar-link bar-link--warm" @click="markWrong">加入易错</button>
			</view>
		</view>
	</view>
</template>

<script>
import { getAudioNarrator } from '@/utils/audio-settings.js'
import {
	speakDictionaryEntryPinyin,
	DICTIONARY_LOCAL_PINYIN_OPTS
} from '@/utils/dictionary-pinyin-speak.js'
import { speakHanziViaPinyinBlend } from '@/utils/hanzi-pinyin-blend-speak.js'
import { stopLocalPinyinAudio } from '@/utils/play-pinyin-local-audio.js'
import pinyinPlayScopeMixin, { PINYIN_PLAY_SCOPES } from '@/mixins/pinyin-play-scope.js'
import { getCurriculumPrefs } from '@/utils/curriculum-storage.js'
import { recordCharLearned, recordCharWrong } from '@/repositories/learning-repository.js'
import { getDictionaryEntry, getDictionaryRelated } from '@/repositories/dictionary-repository.js'
import { startWritePractice } from '@/modules/literacy/usecases/start-write-practice.js'
import PinyinFourLinesRow from '@/components/pinyin-four-lines-row.vue'
import HanziStrokePlayer from '@/components/hanzi-stroke-player.vue'
import MengPageNav from '@/components/meng-page-nav.vue'
import { getMengNavMetrics, mengHeaderBgHeightStyle } from '@/utils/meng-nav-metrics.js'
import { listAllPinyinReadingsForDisplay } from '@/utils/cnchar-spell-display.js'
import cnchar from '@/utils/cnchar-setup.js'
import {
	MENG_ASSETS,
	buildMengAssetSrcCandidates,
	resolveMengAssetUrl
} from '@/utils/mengmeng-assets.js'

export default {
	mixins: [pinyinPlayScopeMixin],
	pinyinPlayScope: PINYIN_PLAY_SCOPES.DICT_RESULT,
	components: {
		PinyinFourLinesRow,
		HanziStrokePlayer,
		MengPageNav
	},
	data() {
		return {
			statusBarPx: 0,
			assets: MENG_ASSETS,
			/** 听读音图 src 候选下标（App 逐级重试） */
			labaImgSrcIndex: 0,
			labaImgFailed: false,
			narrator: 'kid',
			dictPinyinPlaying: false,
			playingWord: '',
			hanzi: '',
			pinyin: '',
			lessonHint: '',
			ext: {
				radical: '-',
				structure: '-',
				strokes: '-',
				words: ['暂无组词'],
				explainText: '',
				strokeShapes: '',
				strokeNames: '',
				tradForm: ''
			},
			sameLesson: [],
			similarChars: [],
			recoTab: 'same',
			resultStrokeAnimating: false,
			/** 与 hanzi-stroke-player 默认 length 一致 */
			tianziLength: 168,
			/** 四线当前高亮列（含间隔符时读音 index * 2） */
			pinyinHighlightCol: -1
		}
	},
	computed: {
		navTitle() {
			const h = String(this.displayHanzi || '').trim()
			if (h && h !== '—') return h
			return '查字'
		},
		radicalDisplay() {
			const r = String(this.ext.radical || '').trim()
			if (!r || r === '-') return '—'
			return r
		},
		metaFootLine() {
			const parts = []
			const trad = String(this.ext.tradForm || '').trim()
			if (trad) parts.push(`繁体 ${trad}`)
			const lesson = String(this.lessonHint || '').trim()
			if (lesson) parts.push(`课次 ${lesson}`)
			return parts.join(' · ')
		},
		wordsList() {
			const w = this.ext.words
			if (!Array.isArray(w) || !w.length) return []
			return w
				.map((x) => String(x || '').trim())
				.filter((x) => x && x !== '暂无组词')
		},
		recoVisibleChars() {
			if (this.recoTab === 'sim') return this.similarChars || []
			return this.sameLesson || []
		},
		/** 多音字列出全部读音（字库文案 + cnchar） */
		pinyinReadingList() {
			const h = String(this.displayHanzi || this.hanzi || '')
				.trim()
				.match(/[\u4e00-\u9fff]/)?.[0]
			if (!h) return []
			return listAllPinyinReadingsForDisplay(h, this.pinyin)
		},
		/** 读音间插入 ·，供四线展示；播放仍用 pinyinReadingList */
		pinyinRowSyllables() {
			const list = this.pinyinReadingList
			if (!list.length) return []
			const out = []
			for (let i = 0; i < list.length; i++) {
				if (i > 0) out.push('·')
				out.push(list[i])
			}
			return out
		},
		pinyinSpeakFallback() {
			const list = this.pinyinReadingList
			if (list.length) return list.join(' ')
			return this.pinyinPlain !== '—' ? this.pinyinPlain : ''
		},
		hasStrokeAnalysis() {
			return !!(this.ext.strokeShapes || this.ext.strokeNames)
		},
		strokeAnalysisTitle() {
			const n = Number(this.ext.strokes)
			if (Number.isFinite(n) && n > 0) return `笔顺分解 · 共 ${n} 画`
			return '笔顺分解'
		},
		labaImgSrcList() {
			return buildMengAssetSrcCandidates(MENG_ASSETS.laba)
		},
		labaImgSrc() {
			const list = this.labaImgSrcList
			if (!list.length) return MENG_ASSETS.laba
			const i = Math.min(this.labaImgSrcIndex, list.length - 1)
			return list[i]
		},
		showLabaImg() {
			return !this.labaImgFailed
		},
		labaFallbackIconSrc() {
			return resolveMengAssetUrl(MENG_ASSETS.laba)
		},
		/** 顶图区高度：状态栏 + 导航 + 向下延伸一段，与下方内容自然衔接 */
		headerBgStyle() {
			return mengHeaderBgHeightStyle(this.statusBarPx, 56)
		},
		bottomBarStyle() {
			return { paddingBottom: 'calc(16rpx + env(safe-area-inset-bottom))' }
		},
		displayHanzi() {
			const c = String(this.hanzi || '').trim().charAt(0)
			if (!c || c === '—') return this.hanzi || '—'
			try {
				if (typeof cnchar.isCnChar === 'function' && !cnchar.isCnChar(c)) return c
			} catch (_) {}
			return c
		},
		pinyinPlain() {
			const list = this.pinyinReadingList
			if (list.length) return list.join(' / ')
			const t = String(this.pinyin || '').replace(/[()（）]/g, '').trim()
			return t || '—'
		}
	},
	watch: {
		sameLesson: {
			immediate: true,
			handler() {
				this.syncRecoTab()
			}
		},
		similarChars() {
			this.syncRecoTab()
		}
	},
	onLoad(query) {
		this.statusBarPx = getMengNavMetrics().statusBarPx
		const hanzi = query.hanzi ? decodeURIComponent(query.hanzi) : ''
		const pinyin = query.pinyin ? decodeURIComponent(query.pinyin) : ''
		const lessonHint = query.lesson ? decodeURIComponent(query.lesson) : ''
		this.resetLabaImgSrc()
		this.loadResultPage({ hanzi, pinyin, lessonHint })
	},
	onShow() {
		this.statusBarPx = getMengNavMetrics().statusBarPx
		this.narrator = getAudioNarrator()
	},
	onHide() {
		this.pinyinHighlightCol = -1
		this.playingWord = ''
		this.$refs.strokePlayer?.stopAnimation()
	},
	onUnload() {
		this.pinyinHighlightCol = -1
		this.playingWord = ''
		this.$refs.strokePlayer?.stopAnimation()
	},
	methods: {
		syncRecoTab() {
			const hasSame = Array.isArray(this.sameLesson) && this.sameLesson.length > 0
			const hasSim = Array.isArray(this.similarChars) && this.similarChars.length > 0
			if (this.recoTab === 'same' && !hasSame && hasSim) this.recoTab = 'sim'
			else if (this.recoTab === 'sim' && !hasSim && hasSame) this.recoTab = 'same'
			else if (!hasSame && hasSim) this.recoTab = 'sim'
			else if (hasSame) this.recoTab = 'same'
		},
		resetLabaImgSrc() {
			this.labaImgSrcIndex = 0
			this.labaImgFailed = false
		},
		onLabaImgError(e) {
			const list = this.labaImgSrcList
			if (this.labaImgSrcIndex < list.length - 1) {
				this.labaImgSrcIndex += 1
				return
			}
			this.labaImgFailed = true
			console.warn('[result] laba.png load failed', this.labaImgSrc, e)
		},
		onStrokeAnimatingChange(v) {
			this.resultStrokeAnimating = !!v
		},
		toggleStrokePlayer() {
			this.$refs.strokePlayer?.toggleAnimation()
		},
		reloadStrokePlayer() {
			this.$nextTick(() => {
				this.$refs.strokePlayer?.reload()
			})
		},
		goBack() {
			this.navigateBackAfterAction()
		},
		navigateBackAfterAction() {
			stopLocalPinyinAudio()
			const pages = typeof getCurrentPages === 'function' ? getCurrentPages() : []
			if (pages.length > 1) {
				uni.navigateBack({ delta: 1 })
				return
			}
			uni.switchTab({ url: '/pages/dictionary/index' })
		},
		markCurrentAsLearned() {
			const h = String(this.hanzi || '')
				.trim()
				.match(/[\u4e00-\u9fff]/)?.[0]
			if (!h) return false
			recordCharLearned(h, getCurriculumPrefs())
			return true
		},
		async loadResultPage(payload) {
			const hanzi = String(payload.hanzi || '').trim()
			let lessonHint = String(payload.lessonHint || '').trim()
			let pinyin = String(payload.pinyin || '').trim()
			this.$refs.strokePlayer?.stopAnimation()
			this.playingWord = ''
			if (!hanzi || hanzi === '—') {
				this.hanzi = hanzi || '—'
				this.pinyin = pinyin
				this.lessonHint = lessonHint
				this.ext = {
					radical: '-',
					structure: '-',
					strokes: '-',
					words: ['暂无组词'],
					explainText: '',
					strokeShapes: '',
					strokeNames: '',
					tradForm: ''
				}
				this.sameLesson = []
				this.similarChars = []
				this.reloadStrokePlayer()
				return
			}
			const entry = await getDictionaryEntry(hanzi, lessonHint)
			if (entry) {
				pinyin = String(pinyin || entry.pinyin || '').replace(/\s+/g, ' ').trim()
				lessonHint = lessonHint || entry.lessonHint || ''
			} else if (pinyin) {
				pinyin = String(pinyin).replace(/\s+/g, ' ').trim()
			}
			const related = await getDictionaryRelated(hanzi, lessonHint)
			const ext = entry
				? {
						radical: entry.radical,
						structure: entry.structure,
						strokes: entry.strokes,
						words: entry.words,
						explainText: entry.explainText || '',
						strokeShapes: entry.strokeShapes || '',
						strokeNames: entry.strokeNames || '',
						tradForm: entry.tradForm || ''
					}
				: {
						radical: '-',
						structure: '-',
						strokes: '-',
						words: ['暂无组词'],
						explainText: '',
						strokeShapes: '',
						strokeNames: '',
						tradForm: ''
					}
			this.resetLabaImgSrc()
			this.hanzi = hanzi
			this.pinyin = pinyin
			this.lessonHint = lessonHint
			this.ext = ext
			this.sameLesson = related.sameLesson || []
			this.similarChars = related.similar || []
			this.syncRecoTab()
			this.reloadStrokePlayer()
			try {
				uni.pageScrollTo({ scrollTop: 0, duration: 0 })
			} catch (_) {}
		},
		async speakCurrentPinyin() {
			if (!this.hanzi || this.hanzi === '—') return
			if (this.dictPinyinPlaying) return
			this.playingWord = ''
			this.dictPinyinPlaying = true
			this.pinyinHighlightCol = -1
			try {
				const ok = await this._pyPlay.run(({ isCancelled }) =>
					speakDictionaryEntryPinyin({
						hanzi: this.hanzi,
						fallbackPinyin: this.pinyinSpeakFallback || this.pinyin,
						narrator: this.narrator,
						...DICTIONARY_LOCAL_PINYIN_OPTS,
						isCancelled,
						onReadingStart: (i) => {
							this.pinyinHighlightCol = Number(i) * 2
						},
						onReadingEnd: () => {
							this.pinyinHighlightCol = -1
						}
					})
				)
				if (!ok) {
					uni.showToast({ title: '暂无本地读音', icon: 'none' })
				}
			} finally {
				this.pinyinHighlightCol = -1
				this.dictPinyinPlaying = false
			}
		},
		async speakWordChip(word) {
			const chars = String(word || '').match(/[\u4e00-\u9fff]/g) || []
			if (!chars.length) return
			this.playingWord = String(word || '').trim()
			this.pinyinHighlightCol = -1
			try {
				const ok = await this._pyPlay.run(async ({ isCancelled }) => {
					let any = false
					for (let i = 0; i < chars.length; i++) {
						if (isCancelled()) return any
						const piece = await speakHanziViaPinyinBlend({
							hanzi: chars[i],
							narrator: this.narrator,
							...DICTIONARY_LOCAL_PINYIN_OPTS,
							isCancelled
						})
						if (piece) any = true
						if (i < chars.length - 1) {
							if (isCancelled()) return any
							await new Promise((r) => setTimeout(r, 220))
						}
					}
					return any
				})
				if (!ok) {
					uni.showToast({ title: '暂无本地读音', icon: 'none' })
				}
			} finally {
				this.playingWord = ''
			}
		},
		goWritePractice() {
			const h = String(this.displayHanzi || this.hanzi || '')
				.trim()
				.match(/[\u4e00-\u9fff]/)?.[0]
			if (!h) {
				uni.showToast({ title: '暂无汉字可练', icon: 'none' })
				return
			}
			void startWritePractice({ hanzi: h })
		},
		markLearned() {
			if (!this.markCurrentAsLearned()) return
			uni.showToast({ title: '已加入学过字库', icon: 'success', duration: 1000 })
		},
		markWrong() {
			const h = String(this.hanzi || '')
				.trim()
				.match(/[\u4e00-\u9fff]/)?.[0]
			if (!h) return
			recordCharWrong(h, 1, getCurriculumPrefs())
			uni.showToast({ title: '已加入易错字', icon: 'none', duration: 1000 })
		},
		async onPickRecoChar(ch) {
			const c = String(ch || '')
				.trim()
				.match(/[\u4e00-\u9fff]/)?.[0]
			if (!c) return
			const prev = String(this.hanzi || '')
				.trim()
				.match(/[\u4e00-\u9fff]/)?.[0]
			this._pyPlay.cancel()
			stopLocalPinyinAudio()
			if (c === prev) {
				uni.showToast({ title: '正在看这个字', icon: 'none', duration: 1000 })
				return
			}
			await this.loadResultPage({
				hanzi: c,
				pinyin: '',
				lessonHint: this.lessonHint
			})
			await this.$nextTick()
			await this.speakCurrentPinyin()
		}
	}
}
</script>

<style scoped>
.page {
	height: 100vh;
	min-height: 100vh;
	background: var(--meng-page-bg);
	box-sizing: border-box;
	display: flex;
	flex-direction: column;
	position: relative;
}

.page-header-bg {
	position: absolute;
	left: 0;
	right: 0;
	top: 0;
	z-index: 0;
	overflow: hidden;
	pointer-events: none;
}

.page-header-bg-img {
	position: absolute;
	inset: 0;
	width: 100%;
	height: 100%;
}

.page-header-bg-fade {
	position: absolute;
	inset: 0;
	background: var(--meng-page-bg);
}

.result-nav {
	position: relative;
	z-index: 2;
	flex-shrink: 0;
}

.nav-right {
	width: 72rpx;
	height: 72rpx;
	display: flex;
	align-items: center;
	justify-content: center;
}

.nav-right-icon {
	font-size: 36rpx;
}

.page-scroll {
	position: relative;
	z-index: 1;
	flex: 1;
	height: 0;
	width: 100%;
	box-sizing: border-box;
}

.hero-section {
	width: 100%;
	box-sizing: border-box;
	padding: 8rpx 24rpx 12rpx;
}

.hero-tianzi-unified {
	position: relative;
	width: 100%;
	background: var(--meng-card-solid);
	border-radius: 28rpx;
	box-shadow: 0 12rpx 36rpx var(--meng-shadow);
	border: 2rpx solid rgba(255, 255, 255, 0.9);
	overflow: hidden;
	box-sizing: border-box;
}

.tianzi-pinyin-block {
	display: flex;
	flex-direction: column;
	align-items: stretch;
	gap: 8rpx;
	width: 100%;
	box-sizing: border-box;
	padding: 12rpx 14rpx 14rpx;
	background: #fff8f0;
	border-bottom: 2rpx solid #e8d5c8;
}

.tianzi-pinyin-edge {
	width: 100%;
	min-width: 0;
	padding: 4rpx 2rpx 2rpx;
	box-sizing: border-box;
}

.pinyin-edge-full {
	width: 100%;
	min-width: 0;
	display: block;
}

.pinyin-edge-full :deep(.pflr--grid) {
	--pfl-cell-h: 116rpx;
}

.pinyin-edge-plain {
	display: block;
	text-align: center;
	font-size: 30rpx;
	line-height: 1.2;
	color: var(--meng-text);
	padding: 12rpx 8rpx;
}

.tianzi-speak-btn {
	align-self: center;
	display: flex;
	align-items: center;
	justify-content: center;
	width: 88rpx;
	padding: 4rpx;
	background: transparent;
	border: none;
}

.tianzi-speak-btn--playing .tianzi-speak-img {
	animation: tianzi-speak-pulse 0.85s ease-in-out infinite;
}

@keyframes tianzi-speak-pulse {
	0%,
	100% {
		transform: scale(1);
	}
	50% {
		transform: scale(1.06);
	}
}

.tianzi-speak-img {
	width: 72rpx;
	height: 72rpx;
	display: block;
}

.tianzi-speak-img--fallback {
	opacity: 0.92;
}

.hero-tianzi-body {
	padding: 8rpx;
	display: flex;
	justify-content: center;
	box-sizing: border-box;
}

.hero-tianzi-body :deep(.hanzi-stroke-player) {
	width: 100%;
}

.hero-tianzi-body :deep(.tianzi-shell) {
	margin: 0 auto;
}

.meta-strip {
	display: flex;
	flex-direction: row;
	align-items: stretch;
	gap: 12rpx;
	margin: 4rpx 24rpx 16rpx;
	box-sizing: border-box;
}

.meta-cell {
	flex: 1;
	min-width: 0;
	padding: 14rpx 8rpx;
	border-radius: 18rpx;
	background: rgba(255, 255, 255, 0.94);
	border: 1rpx solid var(--meng-border);
	box-sizing: border-box;
	text-align: center;
}

.meta-cell--tap {
	border-color: rgba(255, 154, 69, 0.45);
	background: #fff8f0;
}

.meta-cell--tap:active {
	opacity: 0.88;
	transform: scale(0.98);
}

.meta-cell-k {
	display: block;
	font-size: 22rpx;
	color: var(--meng-text-muted);
	margin-bottom: 6rpx;
}

.meta-cell-v {
	display: block;
	font-size: 30rpx;
	font-weight: 700;
	color: var(--meng-text);
	line-height: 1.25;
	word-break: break-all;
}

.meta-cell-v--num {
	font-variant-numeric: tabular-nums;
}

.meta-cell-v--action {
	font-size: 28rpx;
	color: var(--meng-tab-active-text);
}

.info-card {
	margin: 0 24rpx 16rpx;
	padding: 20rpx 22rpx;
	border-radius: 20rpx;
	background: rgba(255, 255, 255, 0.92);
	border: 1rpx solid var(--meng-border);
}

.info-stroke {
	background: #f9fbe7;
	border-color: #c5e1a5;
}

.info-explain {
	background: #fff8f5;
}

.info-card-title {
	display: block;
	font-size: 26rpx;
	font-weight: 700;
	color: var(--meng-text);
	margin-bottom: 10rpx;
}

.info-meta-foot {
	display: block;
	font-size: 24rpx;
	color: var(--meng-text-muted);
	margin-bottom: 10rpx;
	line-height: 1.4;
}

.info-body {
	display: block;
	font-size: 26rpx;
	color: var(--meng-text);
	line-height: 1.55;
}

.stroke-analysis-glyphs {
	display: block;
	width: 100%;
	font-size: 30rpx;
	color: var(--meng-text);
	letter-spacing: 0.14em;
	line-height: 1.5;
	word-break: break-all;
	text-align: center;
	margin-bottom: 8rpx;
}

.stroke-analysis-names {
	display: block;
	width: 100%;
	font-size: 26rpx;
	color: var(--meng-text-secondary);
	line-height: 1.55;
	word-break: break-all;
	text-align: center;
}

.words-wrap {
	display: flex;
	flex-direction: row;
	flex-wrap: wrap;
	margin: -6rpx;
}

.word-chip {
	margin: 6rpx;
	padding: 10rpx 18rpx;
	border-radius: 999rpx;
	background: #e3f2fd;
	font-size: 26rpx;
	color: #1565c0;
	font-weight: 600;
}

.word-chip--playing {
	background: #bbdefb;
	box-shadow: 0 0 0 3rpx rgba(21, 101, 192, 0.28);
}

.reco-section {
	margin: 8rpx 0 24rpx;
}

.reco-head {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: space-between;
	padding: 0 28rpx 12rpx;
	gap: 16rpx;
}

.reco-title {
	font-size: 28rpx;
	font-weight: 700;
	color: var(--meng-text);
}

.reco-tabs {
	display: flex;
	flex-direction: row;
	gap: 8rpx;
}

.reco-tab {
	padding: 8rpx 18rpx;
	border-radius: 999rpx;
	background: rgba(255, 255, 255, 0.9);
	border: 1rpx solid var(--meng-border);
	font-size: 22rpx;
	font-weight: 700;
	color: var(--meng-text-secondary);
}

.reco-tab--on {
	background: #fff0e6;
	border-color: var(--meng-accent-solid);
	color: var(--meng-tab-active-text);
}

.reco-scroll {
	width: 100%;
	white-space: nowrap;
}

.reco-scroll-inner {
	display: flex;
	flex-direction: row;
	padding: 0 24rpx 8rpx;
	gap: 16rpx;
}

.reco-card {
	flex-shrink: 0;
	width: 132rpx;
	padding: 22rpx 12rpx 16rpx;
	border-radius: 22rpx;
	background: var(--meng-card-solid);
	display: flex;
	flex-direction: column;
	align-items: center;
	box-sizing: border-box;
}

.reco-card-same {
	border: 3rpx solid var(--meng-accent-solid);
	box-shadow: 0 6rpx 18rpx var(--meng-shadow-warm);
}

.reco-card-sim {
	border: 3rpx solid #5c9fd6;
	box-shadow: 0 6rpx 16rpx rgba(92, 159, 214, 0.25);
}

.reco-char {
	font-size: 52rpx;
	font-weight: 700;
	color: var(--meng-text);
	margin-bottom: 8rpx;
	line-height: 1.1;
}

.reco-tag {
	font-size: 20rpx;
	color: var(--meng-tab-active-text);
}

.reco-tag-sim {
	color: #2e6ea8;
}

.bottom-spacer {
	height: 24rpx;
}

.bottom-bar {
	flex-shrink: 0;
	display: flex;
	flex-direction: column;
	gap: 10rpx;
	padding: 14rpx 24rpx 0;
	background: rgba(255, 252, 248, 0.96);
	border-top: 1rpx solid var(--meng-border);
	box-shadow: 0 -8rpx 24rpx var(--meng-shadow);
}

.bar-btn {
	width: 100%;
	height: 88rpx;
	line-height: 88rpx;
	border-radius: 999rpx;
	font-size: 32rpx;
	font-weight: 700;
	border: none;
	padding: 0;
	margin: 0;
}

.bar-btn::after {
	border: none;
}

.bar-write {
	background: var(--meng-accent-solid);
	color: #fffef9;
	box-shadow: 0 8rpx 20rpx var(--meng-shadow-warm);
}

.bar-secondary {
	display: flex;
	flex-direction: row;
	gap: 12rpx;
}

.bar-link {
	flex: 1;
	height: 68rpx;
	line-height: 68rpx;
	border-radius: 999rpx;
	font-size: 26rpx;
	font-weight: 700;
	border: 2rpx solid transparent;
	padding: 0;
	margin: 0;
	background: rgba(255, 255, 255, 0.92);
}

.bar-link::after {
	border: none;
}

.bar-link--leaf {
	border-color: rgba(107, 174, 125, 0.55);
	color: #3f7a4c;
}

.bar-link--warm {
	border-color: rgba(255, 154, 69, 0.55);
	color: #c45c1a;
}
</style>
