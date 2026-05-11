<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const apiBase = 'http://127.0.0.1:8000'
const announcement = ref('SPM2 系统今日运行平稳，欢迎使用空间天气预测服务。')

function goToCalc() {
  router.push('/portal/calc')
}

async function loadAnnouncement() {
  try {
    const res = await axios.get(`${apiBase}/api/config`)
    if (res.data && typeof res.data.announcement === 'string' && res.data.announcement.trim() !== '') {
      announcement.value = res.data.announcement
    }
  } catch {
    return
  }
}

onMounted(() => {
  loadAnnouncement()
})
</script>

<template>
  <div class="homeRoot">
    <div class="homeCosmosBackdrop">
      <div class="homeNebulaWash"></div>
      <div class="homeStarSheet homeStarSheetA"></div>
      <div class="homeStarSheet homeStarSheetB"></div>
      <div class="homeStarSheet homeStarSheetC"></div>
    </div>
    <div class="homeForeground">
      <div class="homeLeftPane">
        <div class="homeTopActions">
          <el-button class="homeCoreCta" type="primary" @click="goToCalc">
            进入核心预测系统
          </el-button>
        </div>
        <div class="homeLeftScroll">
          <h1 class="homeMainTitle">
            SPM2 空间天气激波传播预测平台
          </h1>
          <p class="homeSubTitle">
            Shock Propagation Model | Version: 2.0 | Status: Production
          </p>
          <div class="homeAnnounceBanner">
            <div class="homeAnnounceTag">SYSTEM NOTICE</div>
            <div class="homeAnnounceText">{{ announcement }}</div>
          </div>
          <div class="homeArticle">
            <p class="homeBodyText">
              The Shock Propagation Model (SPM) based on an analytic solution of blast waves has been proposed to predict shock arrival times at Earth. Here to reduce the limitations of the SPM theoretical model in real applications and optimize its input parameters, a new version (called SPM2) is presented in order to enhance prediction performance. First, an empirical relationship is established to adjust the initial shock speed, which, as computed from the Type II burst drift rate, often contains observational uncertainties. Second, an additional acceleration/deceleration relation is added to the model to eliminate inherent prediction bias. Third, the propagation direction is derived in order to mitigate the isotropy limitation of blast wave theory in real predictions. Finally, an equivalent shock strength index (ESSI) at the Earth's location to judge whether or not an interplanetary shock will encounter the Earth is implemented in SPM2. Comparisons between the predicted results of SPM2 and those of Shock Time of Arrival (STOA), Interplanetary Shock Propagation (ISPM), and Hakamada-Akasofu-Fry version 2 (HAFv.2) based on similar data samples reveal that the SPM2 model offers generally equivalent prediction accuracy and reliability compared to the existing Fearless Forecast models (STOA, ISPM, and HAFv.2).
            </p>
            <h2 class="homeSectionHeading">
              Inputs
            </h2>
            <p class="homeBodyText">
              The model requires four input parameters:
            </p>
            <ul class="homeList">
              <li class="homeListItem">
                1) the solar surface position where the shock is generated (longitude and latitude, in degrees). The solar surface position of the shock is determined by the position of the CME or the accompanying flare.
              </li>
              <li class="homeListItem">
                2) the initial velocity of the shock (in kilometers per second). The initial velocity of the shock can be estimated from the Type II burst drift rate.
              </li>
              <li class="homeListItem">
                3) the background solar wind velocity (in kilometers per second). The background solar wind velocity is obtained from local observations at 1 AU at the time the shock begins.
              </li>
              <li class="homeListItem">
                4) the duration of the shock disturbance (in hours). The duration of the shock disturbance is determined by the duration of soft X-ray flux exceeding a certain threshold associated with the accompanying flare.
              </li>
            </ul>
            <h2 class="homeSectionHeading">
              Outputs
            </h2>
            <p class="homeBodyText">
              Geoeffectiveness of interplanetary shocks and the time of interplanetary shock arrival at Earth (in hours).
            </p>
            <h2 class="homeSectionHeading">
              Code Languages
            </h2>
            <p class="homeBodyText">
              Python
            </p>
            <h2 class="homeSectionHeading">
              Change Logs
            </h2>
            <ul class="homeList">
              <li class="homeListItem">
                We have refined the model's web introduction and interface to enhance user experience and clarity. [20240628-bjz]
              </li>
              <li class="homeListItem">
                Introducing the updated model along with its revamped interface.[20240927]
              </li>
            </ul>
            <h2 class="homeSectionHeading">
              References
            </h2>
            <p class="homeBodyText">
              [1] ZHAO X, FENG X. Shock Propagation Model version 2 and its application in predicting the arrivals at Earth of interplanetary shocks during Solar Cycle 23[J]. Journal of Geophysical Research: Space Physics, 2014, 119(1): 110.
            </p>
          </div>
        </div>
      </div>
      <div class="homeRightPane">
        <div class="homeVisualFrame">
          <div class="homePlanetPulse">
            <div class="homePlanetSpin">
              <div class="homePlanetBody"></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.homeRoot {
  position: relative;
  width: 100%;
  height: 100vh;
  min-height: 100vh;
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  overflow: hidden;
}

.homeCosmosBackdrop {
  position: absolute;
  inset: 0;
  z-index: -1;
  background-color: #050b14;
  overflow: hidden;
  pointer-events: none;
}

.homeNebulaWash {
  position: absolute;
  inset: 0;
  background-image:
    radial-gradient(ellipse 140% 90% at 50% 110%, rgba(0, 90, 180, 0.35) 0%, transparent 58%),
    radial-gradient(ellipse 70% 55% at 12% 18%, rgba(0, 242, 254, 0.09) 0%, transparent 52%),
    radial-gradient(ellipse 55% 50% at 88% 72%, rgba(40, 120, 220, 0.12) 0%, transparent 48%),
    radial-gradient(circle at 50% 40%, rgba(0, 30, 70, 0.5) 0%, transparent 62%);
}

.homeStarSheet {
  position: absolute;
  left: -10%;
  top: -5%;
  width: 2px;
  height: 2px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 255, 255, 1) 0%, rgba(200, 230, 255, 0.9) 35%, transparent 72%);
  will-change: transform, opacity, box-shadow;
}

.homeStarSheetA {
  opacity: 0.85;
  box-shadow:
    8vw 12vh 0 0 rgba(255, 255, 255, 0.95),
    18vw 28vh 1px 0 rgba(220, 240, 255, 0.85),
    32vw 8vh 0 0 rgba(255, 255, 255, 0.75),
    44vw 42vh 0 0 rgba(200, 220, 255, 0.9),
    58vw 18vh 1px 0 rgba(255, 255, 255, 0.8),
    72vw 55vh 0 0 rgba(230, 245, 255, 0.88),
    88vw 33vh 0 0 rgba(255, 255, 255, 0.78),
    12vw 62vh 1px 0 rgba(210, 235, 255, 0.82),
    26vw 78vh 0 0 rgba(255, 255, 255, 0.9),
    38vw 92vh 0 0 rgba(240, 250, 255, 0.76),
    52vw 68vh 1px 0 rgba(255, 255, 255, 0.84),
    66vw 88vh 0 0 rgba(215, 238, 255, 0.8),
    80vw 72vh 0 0 rgba(255, 255, 255, 0.72),
    94vw 58vh 1px 0 rgba(225, 242, 255, 0.88),
    22vw 38vh 0 0 rgba(255, 255, 255, 0.7),
    48vw 22vh 0 0 rgba(235, 248, 255, 0.86),
    76vw 12vh 1px 0 rgba(255, 255, 255, 0.8);
  animation: homeStarDriftA 72s linear infinite, homeStarTwinkleA 4.2s ease-in-out infinite;
}

.homeStarSheetB {
  opacity: 0.72;
  box-shadow:
    14vw 20vh 1px 0 rgba(255, 255, 255, 0.65),
    28vw 44vh 0 0 rgba(190, 225, 255, 0.7),
    40vw 16vh 0 0 rgba(255, 255, 255, 0.68),
    54vw 62vh 1px 0 rgba(230, 245, 255, 0.72),
    68vw 36vh 0 0 rgba(255, 255, 255, 0.62),
    82vw 74vh 0 0 rgba(205, 232, 255, 0.75),
    8vw 48vh 1px 0 rgba(255, 255, 255, 0.7),
    36vw 82vh 0 0 rgba(220, 240, 255, 0.66),
    62vw 8vh 0 0 rgba(255, 255, 255, 0.74),
    90vw 46vh 1px 0 rgba(235, 250, 255, 0.68),
    20vw 56vh 0 0 rgba(255, 255, 255, 0.6),
    46vw 88vh 0 0 rgba(200, 228, 255, 0.7),
    74vw 28vh 1px 0 rgba(255, 255, 255, 0.65),
    96vw 92vh 0 0 rgba(245, 252, 255, 0.62),
    30vw 4vh 0 0 rgba(255, 255, 255, 0.58),
    56vw 52vh 1px 0 rgba(215, 238, 255, 0.72);
  animation: homeStarDriftB 48s linear infinite, homeStarTwinkleB 3.1s ease-in-out infinite;
}

.homeStarSheetC {
  width: 3px;
  height: 3px;
  opacity: 0.92;
  box-shadow:
    10vw 24vh 2px 0 rgba(0, 242, 254, 0.55),
    24vw 70vh 1px 0 rgba(255, 255, 255, 0.95),
    42vw 36vh 0 0 rgba(180, 230, 255, 0.85),
    60vw 14vh 2px 0 rgba(0, 200, 255, 0.45),
    78vw 60vh 0 0 rgba(255, 255, 255, 0.88),
    92vw 22vh 1px 0 rgba(120, 210, 255, 0.75),
    16vw 88vh 0 0 rgba(255, 255, 255, 0.82),
    34vw 52vh 2px 0 rgba(0, 242, 254, 0.4),
    50vw 96vh 0 0 rgba(240, 250, 255, 0.9),
    86vw 78vh 1px 0 rgba(255, 255, 255, 0.78);
  animation: homeStarDriftC 32s linear infinite, homeStarTwinkleC 2.4s ease-in-out infinite;
}

@keyframes homeStarDriftA {
  0% {
    transform: translate3d(0, 0, 0);
  }
  100% {
    transform: translate3d(-4vw, -110vh, 0);
  }
}

@keyframes homeStarDriftB {
  0% {
    transform: translate3d(0, 15vh, 0);
  }
  100% {
    transform: translate3d(6vw, -95vh, 0);
  }
}

@keyframes homeStarDriftC {
  0% {
    transform: translate3d(0, 40vh, 0) scale(1);
  }
  100% {
    transform: translate3d(-2vw, -85vh, 0) scale(1.02);
  }
}

@keyframes homeStarTwinkleA {
  0%,
  100% {
    opacity: 0.55;
    filter: brightness(0.85);
  }
  40% {
    opacity: 1;
    filter: brightness(1.25);
  }
  70% {
    opacity: 0.75;
    filter: brightness(1.05);
  }
}

@keyframes homeStarTwinkleB {
  0%,
  100% {
    opacity: 0.45;
    filter: brightness(0.8);
  }
  35% {
    opacity: 0.95;
    filter: brightness(1.2);
  }
  60% {
    opacity: 0.6;
    filter: brightness(0.95);
  }
}

@keyframes homeStarTwinkleC {
  0%,
  100% {
    opacity: 0.5;
    filter: brightness(0.9);
  }
  50% {
    opacity: 1;
    filter: brightness(1.35);
  }
}

.homeForeground {
  position: relative;
  z-index: 0;
  display: flex;
  flex-direction: row;
  width: 100%;
  height: 100%;
  min-height: 100vh;
  min-width: 0;
}

.homeLeftPane {
  flex: 0 0 50%;
  width: 50%;
  max-width: 50%;
  height: 100%;
  box-sizing: border-box;
  padding: 40px 60px;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.homeTopActions {
  flex-shrink: 0;
  position: sticky;
  top: 0;
  z-index: 3;
  padding-bottom: 20px;
  margin-bottom: 8px;
  background: linear-gradient(
    180deg,
    rgba(5, 11, 20, 0.92) 0%,
    rgba(5, 11, 20, 0.65) 55%,
    rgba(5, 11, 20, 0) 100%
  );
}

.homeCoreCta {
  height: 52px;
  padding: 0 36px;
  font-size: 1.05rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  border: none !important;
  color: #051018 !important;
  background: linear-gradient(90deg, #00c6ff 0%, #00f2fe 50%, #00e0ff 100%) !important;
  box-shadow:
    0 0 22px rgba(0, 242, 254, 0.75),
    0 0 48px rgba(0, 180, 255, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.35);
}

.homeCoreCta:hover {
  box-shadow:
    0 0 32px rgba(0, 242, 254, 0.95),
    0 0 64px rgba(0, 200, 255, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.45);
}

.homeLeftScroll {
  flex: 1;
  min-height: 0;
  max-height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 28px 32px;
  box-sizing: border-box;
  background: rgba(5, 11, 20, 0.7);
  backdrop-filter: blur(12px);
  border-radius: 16px;
  border: 1px solid rgba(0, 242, 254, 0.2);
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.homeLeftScroll::-webkit-scrollbar {
  display: none;
}

.homeMainTitle {
  margin: 0 0 16px;
  font-size: clamp(1.35rem, 2.2vw, 1.85rem);
  font-weight: 800;
  letter-spacing: 0.06em;
  line-height: 1.35;
  color: #00f2fe;
  text-shadow:
    0 0 14px rgba(0, 242, 254, 0.95),
    0 0 32px rgba(0, 200, 255, 0.55),
    0 0 56px rgba(0, 150, 255, 0.35);
}

.homeSubTitle {
  margin: 0 0 22px;
  font-size: 0.95rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  line-height: 1.6;
  color: #00f2fe;
}

.homeAnnounceBanner {
  position: relative;
  margin: 0 0 26px;
  padding: 14px 18px 14px 22px;
  border-radius: 10px;
  background: linear-gradient(
    90deg,
    rgba(0, 30, 60, 0.85) 0%,
    rgba(0, 60, 110, 0.55) 60%,
    rgba(0, 30, 60, 0.85) 100%
  );
  border: 1px solid rgba(0, 242, 254, 0.55);
  box-shadow:
    0 0 14px rgba(0, 242, 254, 0.35),
    inset 0 0 14px rgba(0, 180, 255, 0.18);
  overflow: hidden;
  animation: homeAnnounceBreath 3.2s ease-in-out infinite;
}

.homeAnnounceBanner::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: linear-gradient(180deg, #00f2fe 0%, #00b4ff 50%, #00f2fe 100%);
  box-shadow: 0 0 12px rgba(0, 242, 254, 0.85);
}

.homeAnnounceTag {
  display: inline-block;
  margin-bottom: 6px;
  padding: 2px 8px;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  color: #00f2fe;
  border: 1px solid rgba(0, 242, 254, 0.55);
  border-radius: 4px;
  background: rgba(0, 242, 254, 0.08);
}

.homeAnnounceText {
  font-size: 0.95rem;
  line-height: 1.7;
  color: #d8eefc;
  text-shadow: 0 0 8px rgba(0, 180, 255, 0.35);
  word-break: break-word;
}

@keyframes homeAnnounceBreath {
  0%,
  100% {
    box-shadow:
      0 0 10px rgba(0, 242, 254, 0.25),
      inset 0 0 10px rgba(0, 180, 255, 0.12);
    border-color: rgba(0, 242, 254, 0.4);
  }
  50% {
    box-shadow:
      0 0 22px rgba(0, 242, 254, 0.6),
      inset 0 0 18px rgba(0, 200, 255, 0.28);
    border-color: rgba(0, 242, 254, 0.85);
  }
}

.homeArticle {
  padding-bottom: 48px;
}

.homeBodyText {
  margin: 0 0 18px;
  font-size: 0.98rem;
  line-height: 1.8;
  color: #a0aec0;
}

.homeSectionHeading {
  margin: 28px 0 14px;
  font-size: 1.12rem;
  font-weight: 700;
  line-height: 1.5;
  color: #00f2fe;
}

.homeList {
  margin: 0 0 18px;
  padding-left: 1.35em;
  color: #a0aec0;
}

.homeListItem {
  margin-bottom: 12px;
  font-size: 0.98rem;
  line-height: 1.8;
  color: #a0aec0;
}

.homeRightPane {
  flex: 0 0 50%;
  width: 50%;
  max-width: 50%;
  height: 100%;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 48px;
  min-height: 0;
}

.homeVisualFrame {
  position: relative;
  width: min(92%, 420px);
  aspect-ratio: 1;
  max-height: min(78vh, 420px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.homePlanetPulse {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 78%;
  height: 78%;
  border-radius: 50%;
  animation: homePlanetGlowPulse 3.6s ease-in-out infinite alternate;
}

.homePlanetSpin {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: homePlanetRotate 22s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite;
}

.homePlanetBody {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background:
    radial-gradient(circle at 30% 26%, rgba(255, 255, 255, 0.42) 0%, rgba(0, 242, 254, 0.28) 12%, transparent 28%),
    radial-gradient(circle at 68% 72%, rgba(0, 40, 120, 0.6) 0%, transparent 42%),
    radial-gradient(circle at 50% 50%, rgba(0, 110, 210, 0.95) 0%, rgba(0, 35, 90, 0.98) 55%, rgba(5, 11, 20, 1) 100%);
  box-shadow:
    inset 14px 18px 36px rgba(0, 242, 254, 0.22),
    inset -28px -36px 48px rgba(0, 0, 0, 0.75),
    inset 0 -12px 28px rgba(0, 180, 255, 0.15),
    0 0 36px rgba(0, 242, 254, 0.55),
    0 0 72px rgba(0, 140, 255, 0.35),
    0 0 120px rgba(0, 80, 200, 0.22);
}

@keyframes homePlanetRotate {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

@keyframes homePlanetGlowPulse {
  0% {
    box-shadow:
      0 0 28px rgba(0, 242, 254, 0.35),
      0 0 56px rgba(0, 120, 220, 0.22),
      0 0 96px rgba(0, 60, 160, 0.12);
    filter: brightness(0.95);
  }
  100% {
    box-shadow:
      0 0 48px rgba(0, 242, 254, 0.75),
      0 0 92px rgba(0, 160, 255, 0.48),
      0 0 140px rgba(0, 100, 220, 0.28);
    filter: brightness(1.08);
  }
}
</style>
