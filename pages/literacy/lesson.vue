<!--
  @file lesson.vue
  @layer L1 表现层
  @description 路由页面源文件：lesson.vue
  @software 萌萌识字移动应用软件 V1.0
  @copyright Copyright (c) 2026 陶流昌. All Rights Reserved.
-->
<template>
	<view class="page lesson-page">
		<view class="lesson-hero">
			<image class="meng-hero-bg-layer" src="/static/mengmeng/hero-bg.png" mode="aspectFill" />
			<view class="meng-hero-sky-layer" />
			<view class="lesson-hero-sky" />
			<meng-status-bar-spacer :height-px="statusBarPx" />
			<meng-page-nav :title="lessonNavTitle" class="lesson-nav" :inset-status-bar="false" />
			<view class="lesson-hero-card">
				<view class="lesson-hero-top">
					<text class="lesson-grade-chip">{{ heroChipText }}</text>
					<text class="lesson-progress-num">{{ progressNumText }}</text>
				</view>
				<view class="lesson-title-row">
					<text class="lesson-title">{{ hint }}</text>
					<text class="lesson-stars-paren">(</text>
					<view class="stars">
						<text
							v-for="n in 5"
							:key="n"
							class="star"
							:class="n <= starFilled ? 'star-on' : 'star-off'"
						>★</text>
					</view>
					<text class="lesson-stars-paren">)</text>
				</view>
				<view
					v-if="showProgressBadges"
					class="lesson-progress-row"
				>
					<template v-if="isPreschool">
						<text v-if="quizPassedForLesson" class="lesson-quiz-badge">找对啦</text>
					</template>
					<template v-else>
						<text v-if="dictationPassedForLesson" class="lesson-quiz-badge lesson-quiz-badge--dictation">听写已达标</text>
						<text v-if="quizPassedForLesson" class="lesson-quiz-badge">小测已通过</text>
						<text v-if="pinyinQuizPassedForLesson" class="lesson-quiz-badge lesson-quiz-badge--pinyin">拼音已通过</text>
					</template>
				</view>
			</view>
		</view>

		<view class="lesson-sheet" :class="{ 'lesson-sheet--preschool': isPreschool }">
			<view
				v-if="isPreschool && playTipText"
				class="rj-content-box rj-content-box--play"
				@tap="onTapSpeakRjContent"
			>
				<text class="rj-content-label">一起玩</text>
				<text class="rj-content-body">{{ playTipText }}</text>
				<text class="rj-content-parent">请爸爸妈妈一起玩 · 点这里听一听</text>
			</view>

			<view v-if="!isPreschool && lessonPinyinChunks.length" class="pinyin-block">
				<text class="pinyin-block-title">本课字母</text>
				<view
					v-for="(chunk, ci) in lessonPinyinChunks"
					:key="'py-chunk-' + ci"
					class="pinyin-homework-wrap"
				>
					<pinyin-four-lines-row
						size="grid"
						interactive
						font-class="font-pinyin-step"
						:syllables="chunk"
						@cell-click="onLessonPinyinCell"
					/>
				</view>
			</view>

			<view v-if="isPreschool && lessonChars.length" class="preschool-wall-head">
				<text class="preschool-wall-title">今天要认的字</text>
				<view
					class="preschool-listen-chip"
					:class="{ 'preschool-listen-chip--on': listeningAll }"
					@tap.stop="onListenAll"
				>
					<text class="preschool-listen-chip-txt">{{ listeningAll ? '正在听…' : '听一听' }}</text>
				</view>
			</view>

			<view
				v-if="lessonChars.length"
				class="card-grid-wrap"
				:class="{ 'card-grid-wrap--preschool': isPreschool }"
			>
				<view
					v-for="(row, i) in lessonChars"
					:id="'lesson-char-' + i"
					:key="row.id != null ? row.id : i"
					class="cell"
					:class="[
						cellClassList(row),
						{
							'cell--preschool': isPreschool,
							'cell--speaking': isPreschool && speakingHanzi === cellHanzi(row)
						}
					]"
				>
					<view v-if="isLearned(row.hanzi)" class="cell-learned-badge" :aria-label="isPreschool ? '认过啦' : '已学'">
						<text class="cell-learned-badge-icon">✓</text>
					</view>
					<view
						v-if="!isPreschool"
						class="cell-py-row"
						@tap.stop="onCellPyTap(row)"
					>
						<text class="cell-py-hint">拼音 · 点读</text>
						<pinyin-four-lines-row
							:syllables="pyTokens(row)"
							size="compact"
							:ink="pinyinInkFor(row)"
						/>
					</view>
					<view class="cell-char-hit" @tap.stop="onCellCharTap(row)">
						<text class="cell-char" :class="charColorClass(row)">{{ row.hanzi }}</text>
					</view>
				</view>
			</view>

			<view v-else-if="!lessonPinyinItems.length" class="empty-lesson">
				<text class="empty-text">{{ emptyLessonText }}</text>
			</view>

			<!-- 学前：找一找紧跟字墙，避免滚到底才发现 -->
			<view v-if="isPreschool && lessonChars.length" class="preschool-find-block">
				<view
					class="preschool-cta preschool-cta--primary"
					:class="{ 'preschool-cta--passed': quizPassedForLesson }"
					@click="onMiniQuiz"
				>
					<text class="preschool-cta-emoji">🔎</text>
					<text class="preschool-cta-label">{{ quizPassedForLesson ? '找对啦 · 再玩' : '找一找' }}</text>
				</view>
				<view class="mode-row mode-row--preschool-more">
					<view class="mode-tile mode-tile--write" @click="onWritePractice">
						<text class="mode-emoji">✍️</text>
						<text class="mode-label">写一写</text>
					</view>
					<view
						class="mode-tile mode-tile--dictation"
						:class="{ 'mode-tile--passed': dictationPassedForLesson }"
						@click="onDictation"
					>
						<text class="mode-emoji">✏️</text>
						<text class="mode-label">听写</text>
					</view>
				</view>
			</view>

			<view class="meng-tip">
				<meng-avatar pose="happy" size="xs" />
				<text class="meng-tip-msg">{{ followTipText }}</text>
			</view>
		</view>

		<view v-if="showModeRow && !isPreschool" class="lesson-practice-card">
			<text class="lesson-practice-title">{{ practiceTitleText }}</text>
			<view class="mode-row">
				<template v-if="lessonChars.length">
					<view
						class="mode-tile mode-tile--dictation"
						:class="{ 'mode-tile--passed': dictationPassedForLesson }"
						@click="onDictation"
					>
						<text class="mode-emoji">✏️</text>
						<text class="mode-label">{{ dictationPassedForLesson ? '听写✓' : '听写' }}</text>
					</view>
					<view class="mode-tile mode-tile--write" @click="onWritePractice">
						<text class="mode-emoji">✍️</text>
						<text class="mode-label">写字</text>
					</view>
					<view class="mode-tile mode-tile--quiz" @click="onMiniQuiz">
						<text class="mode-emoji">⭐</text>
						<text class="mode-label">小测</text>
					</view>
				</template>
				<view
					v-if="canPinyinQuiz"
					class="mode-tile mode-tile--pinyin-quiz"
					@click="onPinyinQuiz"
				>
					<text class="mode-emoji">🔤</text>
					<text class="mode-label">拼音小测</text>
				</view>
			</view>
		</view>

		<lesson-char-drawer
			:visible="charDrawerVisible"
			:hanzi="charDrawerHanzi"
			:pinyin="charDrawerPinyin"
			:preschool-mode="isPreschool"
			@close="closeCharDrawer"
			@detail="onCharDrawerDetail"
			@replay="onCharDrawerReplay"
		/>
	</view>
</template>

<script>
import {
	COL_PROGRESS,
	LIST_TYPE,
	LIST_TYPE_PREFERENCE,
	TEXTBOOK_VERSION_IDS
} from '@/constants/curriculum-schema.js'
import { queryCurriculumChars } from '@/utils/curriculum-db.js'
import {
	buildLessonCharRowsFromRenjiaoItem,
	buildLessonPinyinItemsFromRenjiaoItem,
	filterRenjiaoTextbookSyncLessons,
	getRenjiaoTextbookLoaderParams,
	isRenjiaoTextbookSyncPrefs,
	loadRenjiaoTextbookTexts,
	collectPriorLessonPinyinSymbols
} from '@/utils/renjiao-textbook-loader.js'
import { chunkHomeworkSymbols } from '@/utils/pinyin-homework-chunk.js'
import { getCurriculumPrefs, formatGradeSemesterLabel } from '@/utils/curriculum-storage.js'
import {
	listSpellReadingsForHanzi,
	spellDisplayString
} from '@/utils/cnchar-spell-display.js'
import { makeProgressKey, getUserProgressMap } from '@/utils/user-progress-storage.js'
import {
	putLessonQuizTransfer,
	putLessonDictationTransfer,
	putLessonWriteTransfer,
	putLessonPinyinQuizTransfer
} from '@/utils/lesson-mode-session.js'
import { startWritePractice } from '@/modules/literacy/usecases/start-write-practice.js'
import {
	buildStoredLessonKey,
	hasLessonQuizPassed,
	hasLessonPinyinQuizPassed,
	hasLessonDictationPassed
} from '@/utils/user-lesson-progress-storage.js'
import { orderedUniqueSymbols } from '@/utils/lesson-pinyin-quiz-plan.js'
import { logHanziSpeak } from '@/utils/hanzi-speak-debug-log.js'
import { playOpusForDisplayPinyin, sleep } from '@/utils/play-pinyin-local-audio.js'
import pinyinPlayScopeMixin, { PINYIN_PLAY_SCOPES } from '@/mixins/pinyin-play-scope.js'
import { speakChinese } from '@/utils/speak-hanzi.js'
import { playLessonTargetReading } from '@/utils/lesson-mode-play-target.js'
import PinyinFourLinesRow from '@/components/pinyin-four-lines-row.vue'
import LessonCharDrawer from '@/components/lesson-char-drawer.vue'
import MengAvatar from '@/components/meng-avatar.vue'
import MengPageNav from '@/components/meng-page-nav.vue'
import MengStatusBarSpacer from '@/components/meng-status-bar-spacer.vue'
import { getMengNavMetrics } from '@/utils/meng-nav-metrics.js'
import { splitPinyinDisplayTokens } from '@/utils/pinyin-display-tokens.js'
import { MENG_VOICE, playMengmengVoiceOnce } from '@/utils/mengmeng-voice.js'

export default {
	mixins: [pinyinPlayScopeMixin],
	pinyinPlayScope: PINYIN_PLAY_SCOPES.LESSON_CARD,
	components: {
		PinyinFourLinesRow,
		LessonCharDrawer,
		MengAvatar,
		MengPageNav,
		MengStatusBarSpacer
	},
	data() {
		return {
			statusBarPx: 44,
			hint: '课次字卡',
			lessonChars: [],
			/** 本课字母/音节点读项 */
			lessonPinyinItems: [],
			learnedCount: 0,
			totalChars: 0,
			/** 人教 JSON 课次下标，与课本同步学列表一致 */
			rjLessonIdx: null,
			/** 人教 JSON 该篇 content */
			rjContent: '',
			/** 幼小衔接单元主题（儿童向，如「我的身体」） */
			unitThemeChild: '',
			/** 本课是否曾达到小测通关线（课级 storage，与「已学」字计数独立） */
			quizPassedForLesson: false,
			/** 本课拼音小测是否通关 */
			pinyinQuizPassedForLesson: false,
			/** 本课听写是否达标 */
			dictationPassedForLesson: false,
			charDrawerVisible: false,
			charDrawerHanzi: '',
			charDrawerPinyin: '',
			/** 当年级+学期写字表 / 识字表（hanzi → 1） */
			writingHanziMap: Object.create(null),
			literacyHanziMap: Object.create(null),
			/** 本课多音缓存（hanzi → 1|0） */
			polyHanziMap: Object.create(null),
			/** 幼小衔接：本课连读中 */
			listeningAll: false,
			/** 幼小衔接：就地点读高亮字 */
			speakingHanzi: '',
			speakingClearTimer: null
		}
	},
	computed: {
		isPreschool() {
			const p = getCurriculumPrefs()
			return (
				p.textbook_version_id === TEXTBOOK_VERSION_IDS.MOE_JIBENZIBIAO_300 ||
				Number(p.grade) === 0
			)
		},
		lessonNavTitle() {
			const h = String(this.hint || '').trim()
			return h || '课次字卡'
		},
		gradeSemesterLabel() {
			return formatGradeSemesterLabel(getCurriculumPrefs())
		},
		heroChipText() {
			if (this.isPreschool) {
				return this.unitThemeChild || '一起认字'
			}
			return this.gradeSemesterLabel
		},
		playTipText() {
			return String(this.rjContent || '')
				.replace(/\s+/g, ' ')
				.trim()
		},
		starFilled() {
			const t = this.totalChars
			if (!t) return 0
			return Math.min(5, Math.round((this.learnedCount / t) * 5))
		},
		progressNumText() {
			if (this.isPreschool) {
				if (this.totalChars > 0) {
					if (this.learnedCount >= this.totalChars) return '今天这几个字都贴好啦'
					return `已经认过 ${this.learnedCount} 个啦`
				}
				return '点大字听一听'
			}
			if (this.totalChars > 0) return `已学 ${this.learnedCount}/${this.totalChars} 字`
			if (this.lessonPinyinItems.length) {
				return `本课 ${this.lessonPinyinItems.length} 个拼音`
			}
			return '已学 0/0 字'
		},
		showProgressBadges() {
			if (this.isPreschool) return !!this.quizPassedForLesson
			return !!(
				this.quizPassedForLesson ||
				this.pinyinQuizPassedForLesson ||
				this.dictationPassedForLesson
			)
		},
		practiceTitleText() {
			return this.isPreschool ? '一起玩' : '本课练习'
		},
		emptyLessonText() {
			return this.isPreschool
				? '这课还没有字哦'
				: '本课暂无生字数据，请在「课本同步学」或教材设置中检查课次与字库。'
		},
		lessonPinyinChunks() {
			const list = Array.isArray(this.lessonPinyinItems) ? this.lessonPinyinItems : []
			if (!list.length) return []
			const rows = chunkHomeworkSymbols(list, { maxPerRow: 4, padToMaxPerRow: false })
			return rows.map((row) => row.filter((s) => s != null && String(s).trim()))
		},
		canPinyinQuiz() {
			return orderedUniqueSymbols(this.lessonPinyinItems).length >= 2
		},
		showModeRow() {
			return !!(this.lessonChars.length || this.canPinyinQuiz)
		},
		followTipText() {
			if (this.isPreschool) {
				return '点大字，听一听；再点「找一找」，和萌萌玩游戏'
			}
			if (this.lessonPinyinItems.length && !this.lessonChars.length) {
				return this.canPinyinQuiz
					? '点四线格听读音；点「拼音小测」检查掌握'
					: '点四线格听字母读音'
			}
			if (this.lessonPinyinItems.length) {
				return '点字母格听读音；点汉字看详解'
			}
			return '点汉字看详解；点拼音格听读音'
		}
	},
	onLoad(query) {
		this.refreshStatusBarPx()
		this._lessonLoadQuery(query)
	},
	async onShow() {
		this.refreshStatusBarPx()
		await this.reloadLesson()
		this.refreshProgress()
		this.refreshLessonQuizBadge()
		const lessonKey = buildStoredLessonKey(this.rjLessonIdx, this.hint)
		playMengmengVoiceOnce(MENG_VOICE.LESSON_START, `meng_voice_lesson_${lessonKey}`).catch(
			() => {}
		)
	},
	onHide() {
		this.listeningAll = false
		this.clearSpeakingHighlight()
		this.closeCharDrawer()
	},
	beforeUnmount() {
		this.clearSpeakingHighlight()
	},
	methods: {
		refreshStatusBarPx() {
			this.statusBarPx = getMengNavMetrics().statusBarPx
		},
		cellHanzi(row) {
			return String(row && row.hanzi != null ? row.hanzi : '')
				.trim()
				.charAt(0)
		},
		clearSpeakingHighlight() {
			if (this.speakingClearTimer != null) {
				clearTimeout(this.speakingClearTimer)
				this.speakingClearTimer = null
			}
			this.speakingHanzi = ''
		},
		flashSpeakingHanzi(hanzi) {
			const h = String(hanzi || '').trim().charAt(0)
			if (!h) return
			if (this.speakingClearTimer != null) {
				clearTimeout(this.speakingClearTimer)
				this.speakingClearTimer = null
			}
			this.speakingHanzi = h
			this.speakingClearTimer = setTimeout(() => {
				this.speakingClearTimer = null
				if (this.speakingHanzi === h) this.speakingHanzi = ''
			}, 480)
		},
		async _lessonLoadQuery(query) {
			const rjRaw = query?.rjLesson
			if (rjRaw != null && rjRaw !== '') {
				const n = Number(rjRaw)
				this.rjLessonIdx = Number.isFinite(n) && n >= 0 ? n : null
			} else {
				this.rjLessonIdx = null
			}
			if (this.rjLessonIdx == null) {
				this.hint = query?.hint ? decodeURIComponent(query.hint) : '课次字卡'
			}
			await this.reloadLesson()
			this.refreshProgress()
			this.refreshLessonQuizBadge()
		},
		cellClassList(row) {
			const list = []
			if (this.isLearned(row.hanzi)) list.push('cell-learned')
			return list
		},
		async onCellCharTap(row) {
			const hanzi = String(row && row.hanzi ? row.hanzi : '').trim().charAt(0)
			if (!hanzi) return
			this.listeningAll = false
			/** 幼小衔接：就地播读，不弹抽屉复显 */
			if (this.isPreschool) {
				this.flashSpeakingHanzi(hanzi)
				const py = this.pyShow(row)
				await this._pyPlay.run(({ isCancelled }) =>
					playLessonTargetReading(hanzi, py && py !== '-' ? py : '', { isCancelled })
				)
				return
			}
			/** 先停课页点读，避免与抽屉共用 InnerAudio 互相掐断 */
			try {
				this._pyPlay?.cancel?.()
			} catch (_) {}
			this.charDrawerHanzi = hanzi
			this.charDrawerPinyin = this.pyShow(row)
			this.charDrawerVisible = true
		},
		closeCharDrawer() {
			this.charDrawerVisible = false
		},
		onCharDrawerDetail(payload) {
			const hanzi = String(payload && payload.hanzi ? payload.hanzi : this.charDrawerHanzi).trim()
			const pinyin = String(
				payload && payload.pinyin != null ? payload.pinyin : this.charDrawerPinyin
			).trim()
			this.closeCharDrawer()
			this.openChar({ hanzi, pinyin })
		},
		onCharDrawerReplay() {
			/** 再听由抽屉内播放；此处仅打断本课连读 */
			this.listeningAll = false
		},
		onCellPyTap(row) {
			this.onTapSpeakPinyin(row)
		},
		pyTokens(row) {
			const s = String(this.pyShow(row) || '').trim()
			const tokens = splitPinyinDisplayTokens(s)
			if (tokens.length) return tokens
			return s ? [s] : []
		},
		/** 写字表优先蓝，识字表橙，其它默认；幼小衔接不着色 */
		charColorClass(row) {
			if (this.isPreschool) return ''
			const h = String(row && row.hanzi != null ? row.hanzi : '')
				.trim()
				.charAt(0)
			if (!h) return ''
			if (this.writingHanziMap[h]) return 'cell-char--writing'
			if (this.literacyHanziMap[h]) return 'cell-char--literacy'
			return ''
		},
		/** 单元名「第二单元·我的身体」→ 儿童主题「我的身体」 */
		preschoolThemeFromUnit(unitName, unitTheme) {
			const name = String(unitName || '').trim()
			const i = name.indexOf('·')
			if (i >= 0) {
				const child = name.slice(i + 1).trim()
				if (child) return child
			}
			const theme = String(unitTheme || '').trim()
			return theme || name || '一起认字'
		},
		pinyinInkFor(row) {
			const h = String(row && row.hanzi != null ? row.hanzi : '')
				.trim()
				.charAt(0)
			if (!h) return 'plain'
			return this.polyHanziMap[h] ? 'poly' : 'plain'
		},
		rebuildPolyCacheForLesson() {
			const map = Object.create(null)
			for (const row of this.lessonChars || []) {
				const h = String(row && row.hanzi != null ? row.hanzi : '')
					.trim()
					.charAt(0)
				if (!h || map[h] != null) continue
				map[h] = listSpellReadingsForHanzi(h).length > 1 ? 1 : 0
			}
			this.polyHanziMap = map
		},
		async refreshGradeListMaps() {
			const prefs = {
				...getCurriculumPrefs(),
				list_type_preference: LIST_TYPE_PREFERENCE.ALL
			}
			try {
				const rows = await queryCurriculumChars(prefs)
				const writing = Object.create(null)
				const literacy = Object.create(null)
				for (const r of rows || []) {
					const h = String(r && r.hanzi != null ? r.hanzi : '')
						.trim()
						.charAt(0)
					if (!h) continue
					if (r.list_type === LIST_TYPE.XIEZI) writing[h] = 1
					else if (r.list_type === LIST_TYPE.SHIZI) literacy[h] = 1
				}
				this.writingHanziMap = writing
				this.literacyHanziMap = literacy
			} catch (e) {
				console.warn('[lesson] refreshGradeListMaps', e)
				this.writingHanziMap = Object.create(null)
				this.literacyHanziMap = Object.create(null)
			}
		},
		async reloadLesson() {
			const prefs = getCurriculumPrefs()
			await this.refreshGradeListMaps()
			if (isRenjiaoTextbookSyncPrefs(prefs) && this.rjLessonIdx != null) {
				const loaderParams = getRenjiaoTextbookLoaderParams(prefs)
				const rows = await loadRenjiaoTextbookTexts(loaderParams)
				const syncLessons = filterRenjiaoTextbookSyncLessons(rows)
				const item = syncLessons[this.rjLessonIdx]
				if (!item) {
					this.lessonChars = []
					this.lessonPinyinItems = []
					this.totalChars = 0
					this.rjContent = ''
					this.unitThemeChild = ''
					this.hint = '课次字卡'
					this.polyHanziMap = Object.create(null)
					this.setLessonNavTitle()
					return
				}
				this.hint = String(item.title || '课次字卡')
				this.rjContent = String(item.content != null ? item.content : '').trim()
				this.unitThemeChild = this.preschoolThemeFromUnit(item.unitName, item.unitTheme)
				this.lessonChars = buildLessonCharRowsFromRenjiaoItem(item)
				this.lessonPinyinItems = buildLessonPinyinItemsFromRenjiaoItem(item)
				this.totalChars = this.lessonChars.length
				this.rebuildPolyCacheForLesson()
				this.setLessonNavTitle()
				return
			}
			this.rjContent = ''
			this.unitThemeChild = ''
			this.lessonPinyinItems = []
			const rows = await queryCurriculumChars(getCurriculumPrefs())
			this.lessonChars = rows.filter((r) => String(r.lesson_hint || '未分课次') === this.hint)
			this.totalChars = this.lessonChars.length
			this.rebuildPolyCacheForLesson()
			this.setLessonNavTitle()
		},
		async onLessonPinyinCell(payload) {
			const py = payload && payload.syllable != null ? String(payload.syllable).trim() : ''
			if (!py) return
			logHanziSpeak('lesson.pinyin_item.tap', { py })
			const ok = await this._pyPlay.run(({ isCancelled }) =>
				playOpusForDisplayPinyin(py, { isCancelled })
			)
			logHanziSpeak('lesson.pinyin_item.play_done', { py, ok })
		},
		setLessonNavTitle() {
			const t = this.hint.length > 16 ? `${this.hint.slice(0, 15)}…` : this.hint
			uni.setNavigationBarTitle({ title: t || '课次字卡' })
		},
		refreshProgress() {
			const prefs = getCurriculumPrefs()
			const map = getUserProgressMap()
			let n = 0
			for (const row of this.lessonChars) {
				const h = String(row.hanzi || '').trim().charAt(0)
				if (!h) continue
				const key = makeProgressKey(
					prefs.textbook_version_id,
					prefs.grade,
					prefs.semester,
					h
				)
				const rec = map[key]
				if (rec && Number(rec[COL_PROGRESS.learned]) === 1) n++
			}
			this.learnedCount = n
		},
		refreshLessonQuizBadge() {
			const p = getCurriculumPrefs()
			const dims = {
				textbook_version_id: p.textbook_version_id,
				grade: p.grade,
				semester: p.semester
			}
			const lk = buildStoredLessonKey(this.rjLessonIdx, this.hint)
			this.quizPassedForLesson = hasLessonQuizPassed(dims, lk)
			this.pinyinQuizPassedForLesson = hasLessonPinyinQuizPassed(dims, lk)
			this.dictationPassedForLesson = hasLessonDictationPassed(dims, lk)
		},
		isLearned(hanzi) {
			const h = String(hanzi || '').trim().charAt(0)
			if (!h) return false
			const prefs = getCurriculumPrefs()
			const key = makeProgressKey(
				prefs.textbook_version_id,
				prefs.grade,
				prefs.semester,
				h
			)
			const rec = getUserProgressMap()[key]
			return !!(rec && Number(rec[COL_PROGRESS.learned]) === 1)
		},
		pyShow(row) {
			let s = String(row.pinyin || '').replace(/\s+/g, ' ').trim()
			if (!s && row.hanzi) {
				try {
					const c = String(row.hanzi).trim().charAt(0)
					if (c) s = spellDisplayString(c, 'tone', 'poly', 'low') || ''
				} catch (_) {}
			}

			return s ? s : '-'
		},
		openChar(row) {
			const p = getCurriculumPrefs()
			const lesson = encodeURIComponent(this.hint || '')
			const pyRaw =
				row && row.pinyin != null && String(row.pinyin).trim()
					? String(row.pinyin).trim()
					: this.pyShow(row)
			const py = pyRaw && pyRaw !== '-' ? pyRaw : ''
			const pyQ = py ? `&pinyin=${encodeURIComponent(py)}` : ''
			const url = `/pages/char/detail?hanzi=${encodeURIComponent(row.hanzi || '')}&grade=${p.grade}&semester=${encodeURIComponent(p.semester)}&lesson=${lesson}${pyQ}`
			uni.navigateTo({ url })
		},
		onTapSpeakRjContent() {
			if (!this.rjContent) return
			speakChinese(this.rjContent)
		},
		async onTapSpeakPinyin(row) {
			const py = String(this.pyShow(row) || '').trim()
			logHanziSpeak('lesson.py_row.tap', { py, hanzi: row && row.hanzi })
			if (!py || py === '-') {
				uni.showToast({ title: '暂无拼音', icon: 'none' })
				return
			}
			const ok = await this._pyPlay.run(({ isCancelled }) =>
				playOpusForDisplayPinyin(py, { isCancelled })
			)
			logHanziSpeak('lesson.py_row.play_done', { py, ok })
		},
		onDictation() {
			if (!this.lessonChars.length) return
			const rows = this.lessonChars.map((r) => ({
				hanzi: String(r.hanzi || '').trim(),
				pinyin: this.pyShow(r)
			}))
			putLessonDictationTransfer({
				lessonTitle: this.hint,
				rjLessonIdx: this.rjLessonIdx,
				rows
			})
			let q = ''
			if (this.rjLessonIdx != null) q = `rjLesson=${encodeURIComponent(String(this.rjLessonIdx))}`
			else q = `hint=${encodeURIComponent(this.hint || '')}`
			uni.navigateTo({ url: `/pages/literacy/lesson-dictation?${q}` })
		},
		onMiniQuiz() {
			if (!this.lessonChars.length) return
			const rows = this.lessonChars.map((r) => ({
				hanzi: String(r.hanzi || '').trim(),
				pinyin: this.pyShow(r)
			}))
			putLessonQuizTransfer({
				lessonTitle: this.hint,
				rjLessonIdx: this.rjLessonIdx,
				rows,
				preschoolMode: !!this.isPreschool
			})
			let q = ''
			if (this.rjLessonIdx != null) q = `rjLesson=${encodeURIComponent(String(this.rjLessonIdx))}`
			else q = `hint=${encodeURIComponent(this.hint || '')}`
			uni.navigateTo({ url: `/pages/literacy/lesson-quiz?${q}` })
		},
		scrollSpeakingCellIntoView(index) {
			const i = Number(index)
			if (!Number.isFinite(i) || i < 0) return
			this.$nextTick(() => {
				try {
					const q = uni.createSelectorQuery().in(this)
					q.select(`#lesson-char-${i}`).boundingClientRect()
					q.selectViewport().scrollOffset()
					q.exec((res) => {
						const rect = res && res[0]
						const offset = res && res[1]
						if (!rect || !offset) return
						let winH = 640
						try {
							winH = uni.getSystemInfoSync().windowHeight || winH
						} catch (_) {}
						const visibleTop = 96
						const visibleBottom = winH - 48
						if (rect.top >= visibleTop && rect.bottom <= visibleBottom) return
						const target = Math.max(0, offset.scrollTop + rect.top - winH * 0.3)
						uni.pageScrollTo({ scrollTop: target, duration: 180 })
					})
				} catch (e) {
					console.warn('[lesson] scrollSpeakingCellIntoView', e)
				}
			})
		},
		async onListenAll() {
			if (!this.lessonChars.length) return
			/** 再点一次可停下，避免小屏连读时无法中断 */
			if (this.listeningAll) {
				this.listeningAll = false
				try {
					this._pyPlay?.cancel?.()
				} catch (_) {}
				this.clearSpeakingHighlight()
				return
			}
			this.closeCharDrawer()
			this.listeningAll = true
			/** 字间停顿：给孩子跟上节奏（播完后再空约 1 秒） */
			const gapMs = 1100
			try {
				for (let i = 0; i < this.lessonChars.length; i++) {
					if (!this.listeningAll) break
					const row = this.lessonChars[i]
					const hanzi = String(row.hanzi || '').trim().charAt(0)
					if (!hanzi) continue
					if (this.speakingClearTimer != null) {
						clearTimeout(this.speakingClearTimer)
						this.speakingClearTimer = null
					}
					this.speakingHanzi = hanzi
					this.scrollSpeakingCellIntoView(i)
					const py = this.pyShow(row)
					await this._pyPlay.run(({ isCancelled }) =>
						playLessonTargetReading(hanzi, py && py !== '-' ? py : '', {
							isCancelled: () => isCancelled() || !this.listeningAll
						})
					)
					if (!this.listeningAll) break
					await sleep(gapMs)
				}
			} catch (e) {
				console.warn('[lesson] onListenAll', e)
			} finally {
				this.listeningAll = false
				this.clearSpeakingHighlight()
			}
		},
		async onPinyinQuiz() {
			const symbols = orderedUniqueSymbols(this.lessonPinyinItems)
			if (symbols.length < 2) {
				uni.showToast({ title: '本课至少需要 2 个拼音', icon: 'none' })
				return
			}
			let priorSymbols = []
			if (this.rjLessonIdx != null) {
				try {
					const prefs = getCurriculumPrefs()
					const loaderParams = getRenjiaoTextbookLoaderParams(prefs) || {
						grade: prefs.grade,
						semester: prefs.semester
					}
					const rows = await loadRenjiaoTextbookTexts(loaderParams)
					const syncLessons = filterRenjiaoTextbookSyncLessons(rows)
					priorSymbols = collectPriorLessonPinyinSymbols(syncLessons, this.rjLessonIdx)
				} catch (e) {
					console.warn('[lesson] prior pinyin for quiz', e)
					priorSymbols = []
				}
			}
			putLessonPinyinQuizTransfer({
				lessonTitle: this.hint,
				rjLessonIdx: this.rjLessonIdx,
				symbols,
				priorSymbols
			})
			let q = ''
			if (this.rjLessonIdx != null) q = `rjLesson=${encodeURIComponent(String(this.rjLessonIdx))}`
			else q = `hint=${encodeURIComponent(this.hint || '')}`
			uni.navigateTo({ url: `/pages/literacy/lesson-pinyin-quiz?${q}` })
		},
		async onWritePractice() {
			if (!this.lessonChars.length) {
				uni.showToast({ title: '本课暂无生字', icon: 'none' })
				return
			}
			const seen = new Set()
			const rows = []
			for (const r of this.lessonChars) {
				const hanzi = String(r.hanzi || '').trim().match(/[\u4e00-\u9fff]/)?.[0] || ''
				if (!hanzi || seen.has(hanzi)) continue
				seen.add(hanzi)
				rows.push({ hanzi, pinyin: this.pyShow(r) })
			}
			if (!rows.length) {
				uni.showToast({ title: '本课暂无生字', icon: 'none' })
				return
			}
			// 先门禁再写入 transfer，避免配额失败后残留传参
			const ok = await startWritePractice({ fromLesson: true, deferNavigate: true })
			if (!ok) return
			putLessonWriteTransfer({
				lessonTitle: this.hint,
				rjLessonIdx: this.rjLessonIdx,
				rows
			})
			uni.navigateTo({ url: '/pages/literacy/write-practice?from=lesson' })
		}
	}
}
</script>

<style scoped>
.lesson-page {
	min-height: 100vh;
	padding: 0 0 48rpx;
	box-sizing: border-box;
	background: var(--meng-page-bg);
}

.lesson-hero {
	position: relative;
	padding: 0 20rpx 22rpx;
	box-sizing: border-box;
	overflow: hidden;
}

.lesson-nav {
	position: relative;
	z-index: 3;
	margin-left: -20rpx;
	margin-right: -20rpx;
}

.lesson-hero-sky {
	position: absolute;
	left: 0;
	right: 0;
	top: 0;
	height: 160rpx;
	background: rgba(255, 255, 255, 0);
	pointer-events: none;
}

.lesson-hero-card {
	position: relative;
	z-index: 1;
	padding: 14rpx 18rpx 12rpx;
	border-radius: 24rpx;
	background: rgba(255, 255, 255, 0.9);
	border: 2rpx solid rgba(255, 255, 255, 0.95);
	box-shadow:
		0 8rpx 28rpx rgba(255, 150, 180, 0.12),
		0 6rpx 16rpx var(--meng-shadow, rgba(44, 36, 25, 0.05));
}

.lesson-hero-top {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: space-between;
	gap: 12rpx;
	margin-bottom: 6rpx;
}

.lesson-grade-chip {
	display: inline-flex;
	flex-shrink: 0;
	padding: 4rpx 12rpx;
	border-radius: 999rpx;
	font-size: 20rpx;
	font-weight: 600;
	color: #c44d6a;
	background: #ffd4f0;
	border: 1rpx solid rgba(255, 120, 160, 0.35);
}

.lesson-title-row {
	display: flex;
	flex-direction: row;
	align-items: baseline;
	flex-wrap: wrap;
	gap: 2rpx 4rpx;
}

.lesson-title {
	font-size: 32rpx;
	font-weight: 800;
	color: var(--meng-text, #2c2419);
	line-height: 1.25;
	letter-spacing: 0.5rpx;
}

.lesson-stars-paren {
	font-size: 26rpx;
	font-weight: 600;
	color: var(--meng-text-secondary, #6d5e52);
	line-height: 1.25;
}

.lesson-progress-row {
	display: flex;
	flex-direction: row;
	align-items: center;
	flex-wrap: wrap;
	gap: 8rpx;
	margin-top: 8rpx;
}

.lesson-progress-num {
	font-size: 22rpx;
	color: var(--meng-text-secondary, #6d5e52);
	font-weight: 600;
	flex: 1;
	min-width: 0;
	text-align: right;
}

.lesson-quiz-badge {
	display: inline-flex;
	margin: 0;
	padding: 2rpx 10rpx;
	font-size: 18rpx;
	font-weight: 700;
	color: #2e7d32;
	background: #d4f0dc;
	border-radius: 999rpx;
	border: 1rpx solid rgba(111, 186, 125, 0.4);
}

.lesson-quiz-badge--pinyin {
	color: #1565c0;
	background: #d4eefc;
	border-color: rgba(30, 136, 229, 0.35);
}

.lesson-quiz-badge--dictation {
	color: #6a1b9a;
	background: #f3e5f5;
	border-color: rgba(156, 39, 176, 0.35);
}

.mode-tile--pinyin-quiz {
	background: #64b5f6;
}

.lesson-sheet {
	position: relative;
	z-index: 2;
	margin: -16rpx 20rpx 0;
	padding: 18rpx 18rpx 20rpx;
	border-radius: 28rpx;
	background: rgba(255, 255, 255, 0.88);
	border: 2rpx solid rgba(255, 255, 255, 0.95);
	box-shadow:
		0 -8rpx 36rpx rgba(255, 150, 180, 0.1),
		0 16rpx 40rpx var(--meng-shadow, rgba(44, 36, 25, 0.06));
	box-sizing: border-box;
}

.rj-content-box {
	margin-bottom: 12rpx;
	padding: 16rpx 18rpx;
	background: #fafafa;
	border-radius: 12rpx;
	border: 1rpx solid #eee;
}

.rj-content-box--play {
	background: #fff8f0;
	border: 2rpx solid rgba(255, 180, 120, 0.45);
	border-radius: 20rpx;
	margin-bottom: 18rpx;
}

.rj-content-box:active {
	opacity: 0.88;
}

.rj-content-label {
	display: block;
	font-size: 22rpx;
	color: #9e9e9e;
	margin-bottom: 8rpx;
}

.rj-content-box--play .rj-content-label {
	font-size: 24rpx;
	font-weight: 800;
	color: #c44d6a;
}

.rj-content-body {
	display: block;
	font-size: 26rpx;
	color: #5d4037;
	line-height: 1.65;
	white-space: pre-wrap;
	word-break: break-all;
}

.rj-content-box--play .rj-content-body {
	font-size: 30rpx;
	font-weight: 600;
	color: var(--meng-text, #2c2419);
	line-height: 1.5;
}

.rj-content-parent {
	display: block;
	margin-top: 10rpx;
	font-size: 20rpx;
	color: var(--meng-text-muted, #8a8076);
	line-height: 1.35;
}

.preschool-wall-head {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: space-between;
	gap: 12rpx;
	margin: 4rpx 0 12rpx;
}

.preschool-wall-title {
	flex: 1;
	min-width: 0;
	font-size: 28rpx;
	font-weight: 800;
	color: var(--meng-text, #2c2419);
	letter-spacing: 0.5rpx;
}

.preschool-listen-chip {
	flex-shrink: 0;
	padding: 10rpx 22rpx;
	border-radius: 999rpx;
	background: #7eb8ff;
	box-shadow: 0 4rpx 12rpx rgba(64, 140, 220, 0.25);
}

.preschool-listen-chip:active {
	opacity: 0.9;
	transform: scale(0.97);
}

.preschool-listen-chip--on {
	background: #5a9de8;
	box-shadow: 0 0 0 4rpx rgba(126, 184, 255, 0.45);
}

.preschool-listen-chip-txt {
	font-size: 24rpx;
	font-weight: 800;
	color: #fff;
	letter-spacing: 0.5rpx;
}

.preschool-find-block {
	margin-top: 16rpx;
	display: flex;
	flex-direction: column;
	gap: 10rpx;
}

.preschool-cta-col {
	display: flex;
	flex-direction: column;
	gap: 12rpx;
}

.preschool-cta {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: center;
	gap: 12rpx;
	padding: 22rpx 20rpx;
	border-radius: 22rpx;
	box-shadow:
		0 8rpx 18rpx rgba(44, 36, 25, 0.1),
		inset 0 2rpx 0 rgba(255, 255, 255, 0.4);
}

.preschool-cta:active {
	opacity: 0.92;
	transform: scale(0.98);
}

.preschool-cta--primary {
	background: #ffd060;
	min-height: 96rpx;
}

.preschool-cta--passed {
	box-shadow:
		0 8rpx 18rpx rgba(44, 36, 25, 0.1),
		inset 0 0 0 3rpx rgba(255, 255, 255, 0.85);
}

.preschool-cta--secondary {
	background: #7eb8ff;
	min-height: 80rpx;
}

.preschool-cta-emoji {
	font-size: 36rpx;
	line-height: 1;
}

.preschool-cta-label {
	font-size: 34rpx;
	font-weight: 800;
	color: rgba(255, 255, 255, 0.98);
	text-shadow: 0 1rpx 4rpx rgba(0, 0, 0, 0.12);
	letter-spacing: 1rpx;
}

.mode-row--preschool-more {
	margin-top: 4rpx;
}

.card-grid-wrap--preschool .cell--preschool {
	flex: 0 0 46%;
	width: 46%;
	max-width: 46%;
	margin: 8rpx 4% 8rpx 0;
	padding: 28rpx 12rpx 24rpx;
}

.card-grid-wrap--preschool .cell--preschool:nth-child(3n) {
	margin-right: 4%;
}

.card-grid-wrap--preschool .cell--preschool:nth-child(2n) {
	margin-right: 0;
}

.cell--preschool .cell-char {
	font-size: 112rpx;
}

.cell--speaking {
	border-color: rgba(126, 184, 255, 0.95);
	background: #eef6ff;
	box-shadow: 0 8rpx 20rpx rgba(64, 140, 220, 0.22);
	transform: scale(1.04);
	transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease,
		border-color 0.18s ease;
	z-index: 2;
}

.cell--preschool.cell--speaking .cell-char {
	color: #2f6fed;
}

.lesson-sub {
	display: block;
	font-size: 22rpx;
	color: #8a8279;
	line-height: 1.45;
}

.lesson-practice-card {
	position: relative;
	z-index: 2;
	margin: 12rpx 20rpx 24rpx;
	padding: 14rpx 16rpx 16rpx;
	border-radius: 24rpx;
	background: rgba(255, 255, 255, 0.92);
	border: 2rpx solid rgba(255, 255, 255, 0.95);
	box-shadow:
		0 8rpx 28rpx rgba(255, 150, 180, 0.1),
		0 12rpx 32rpx var(--meng-shadow, rgba(44, 36, 25, 0.06));
	box-sizing: border-box;
}

.lesson-practice-title {
	display: block;
	margin-bottom: 10rpx;
	font-size: 26rpx;
	font-weight: 800;
	color: var(--meng-text, #2c2419);
	letter-spacing: 0.5rpx;
}

.mode-row {
	display: flex;
	flex-direction: row;
	justify-content: space-between;
	gap: 12rpx;
	margin-bottom: 0;
}

.mode-tile {
	flex: 1;
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	padding: 12rpx 6rpx 10rpx;
	border-radius: 18rpx;
	box-shadow:
		0 6rpx 14rpx rgba(44, 36, 25, 0.08),
		inset 0 2rpx 0 rgba(255, 255, 255, 0.45);
}

.mode-tile:active {
	opacity: 0.92;
	transform: scale(0.98);
}

.mode-tile--dictation {
	background: #7eb8ff;
}

.mode-tile--passed {
	box-shadow:
		0 6rpx 14rpx rgba(44, 36, 25, 0.08),
		inset 0 0 0 3rpx rgba(255, 255, 255, 0.85);
}

.mode-tile--write {
	background: #e8a070;
}

.mode-tile--quiz {
	background: #ffd060;
}

.mode-emoji {
	font-size: 30rpx;
	margin-bottom: 2rpx;
	line-height: 1.1;
}

.mode-label {
	font-size: 22rpx;
	font-weight: 800;
	color: rgba(255, 255, 255, 0.95);
	text-shadow: 0 1rpx 4rpx rgba(0, 0, 0, 0.12);
}

.card-grid-wrap {
	position: relative;
	display: flex;
	flex-direction: row;
	flex-wrap: wrap;
	margin: -6rpx;
}

.cell {
	position: relative;
	z-index: 1;
	flex: 0 0 31%;
	width: 31%;
	max-width: 31%;
	box-sizing: border-box;
	margin: 6rpx 3.5% 6rpx 0;
	padding: 18rpx 10rpx 14rpx;
	text-align: center;
	background: #fff;
	border-radius: 22rpx;
	border: 2rpx solid rgba(255, 220, 200, 0.65);
	box-shadow: 0 6rpx 18rpx rgba(44, 36, 25, 0.05);
}

.cell:nth-child(3n) {
	margin-right: 0;
}

.cell-learned {
	border-color: rgba(127, 212, 154, 0.75);
	background: #fff;
	box-shadow: 0 6rpx 16rpx rgba(90, 160, 110, 0.12);
}

.cell-learned-badge {
	position: absolute;
	top: 6rpx;
	right: 6rpx;
	z-index: 3;
	width: 36rpx;
	height: 36rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	border-radius: 50%;
	background: linear-gradient(145deg, #8ee4a8 0%, #5cb87a 100%);
	border: 2rpx solid #fff;
	box-shadow: 0 4rpx 10rpx rgba(46, 125, 50, 0.28);
	pointer-events: none;
}

.cell-learned-badge-icon {
	font-size: 22rpx;
	font-weight: 800;
	color: #fff;
	line-height: 1;
}

.cell-char-hit {
	position: relative;
	padding: 6rpx 0 0;
	min-height: 0;
}

.cell-char {
	display: block;
	font-size: 88rpx;
	font-weight: 400;
	color: var(--meng-chocolate, #5c3d2e);
	line-height: 1.05;
	-webkit-font-smoothing: antialiased;
}

.cell-char--literacy {
	color: #e8783a;
}

.cell-char--writing {
	color: #2f6fed;
}

.cell-py-row {
	width: 100%;
	min-width: 0;
	margin: 0 0 8rpx;
	padding: 8rpx 4rpx 6rpx;
	min-height: 96rpx;
	box-sizing: border-box;
	background: #fff5f8;
	border-radius: 14rpx;
	border: 1rpx solid rgba(255, 200, 180, 0.4);
}

.cell-py-row:active {
	opacity: 0.9;
	background: #fff0f5;
}

.cell-py-hint {
	display: block;
	font-size: 18rpx;
	color: #c44d6a;
	margin-bottom: 4rpx;
	line-height: 1.2;
	font-weight: 600;
}


.pinyin-block {
	margin-bottom: 24rpx;
}

.pinyin-block-title {
	display: block;
	font-size: 28rpx;
	font-weight: 800;
	color: var(--meng-text, #3d3832);
	margin-bottom: 14rpx;
}

.pinyin-homework-wrap {
	margin-bottom: 14rpx;
	padding: 8rpx 6rpx;
	border-radius: 18rpx;
	background: rgba(255, 255, 255, 0.92);
	box-sizing: border-box;
}

.pinyin-homework-wrap:last-child {
	margin-bottom: 0;
}

.empty-lesson {
	padding: 40rpx 24rpx;
	background: #fff0f5;
	border-radius: 22rpx;
	border: 2rpx dashed rgba(255, 180, 200, 0.45);
}

.empty-text {
	font-size: 26rpx;
	color: var(--meng-text-muted, #8a8076);
	line-height: 1.55;
}

.meng-tip {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: center;
	margin-top: 16rpx;
	padding: 16rpx 18rpx;
	background: #fff0f5;
	border-radius: 20rpx;
	border: 1rpx solid rgba(255, 200, 180, 0.35);
}

.meng-tip-msg {
	flex: 1;
	min-width: 0;
	margin-left: 10rpx;
	font-size: 24rpx;
	color: var(--meng-tip-text, #7a5f2a);
	font-weight: 500;
	line-height: 1.45;
}

.stars {
	display: inline-flex;
	flex-direction: row;
	flex-shrink: 0;
	align-items: baseline;
	margin: 0 1rpx;
}

.star {
	font-size: 22rpx;
	margin-right: 1rpx;
	line-height: 1;
	line-height: 1;
}

.star-on {
	color: #ff9a3d;
	text-shadow: 0 2rpx 6rpx rgba(255, 140, 60, 0.35);
}

.star-off {
	color: #e8e0d8;
}
</style>
