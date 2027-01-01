# Changelog

## [0.3.0](https://github.com/mccomark21/fantasy-hoops-lab/compare/v0.2.0...v0.3.0) (2027-01-01)


### Features

* **adds:** add playoff and this-week win chance columns to the Free agents page ([#311](https://github.com/mccomark21/fantasy-hoops-lab/issues/311)) ([7b9741f](https://github.com/mccomark21/fantasy-hoops-lab/commit/7b9741fc8cd68a003a162d39b0917b13d5a7643f))
* **adds:** choose the stream-spot holders by weekly win chance ([d99d915](https://github.com/mccomark21/fantasy-hoops-lab/commit/d99d915cce51b7c814ab5637e72a848a343c1570))
* **bluesky:** open the X composer with the weekly Skyline post ([#327](https://github.com/mccomark21/fantasy-hoops-lab/issues/327)) ([f04f8ea](https://github.com/mccomark21/fantasy-hoops-lab/commit/f04f8ea39d42647f14c7ff975c87bb0fbd03db2b))
* **core:** add a matchup win chance module with a playoff mode ([#305](https://github.com/mccomark21/fantasy-hoops-lab/issues/305)) ([72dd892](https://github.com/mccomark21/fantasy-hoops-lab/commit/72dd8928cadca61cbb73da6e3072021cd3fb51de)), refs [#292](https://github.com/mccomark21/fantasy-hoops-lab/issues/292)
* **core:** count only the games a player will play in the win chance ([#314](https://github.com/mccomark21/fantasy-hoops-lab/issues/314)) ([cdb1fff](https://github.com/mccomark21/fantasy-hoops-lab/commit/cdb1fffb8eaebbc681a02c4a55a0dd2bc8686b61)), refs [#310](https://github.com/mccomark21/fantasy-hoops-lab/issues/310)
* **fetch:** read the Basketball Monster projections page with Playwright ([#302](https://github.com/mccomark21/fantasy-hoops-lab/issues/302)) ([666197c](https://github.com/mccomark21/fantasy-hoops-lab/commit/666197c325dbdf259fb949c1e3d8f6dc13fe6632)), refs [#301](https://github.com/mccomark21/fantasy-hoops-lab/issues/301)
* **fetch:** save the time of each personal foul ([#284](https://github.com/mccomark21/fantasy-hoops-lab/issues/284)) ([c10d26f](https://github.com/mccomark21/fantasy-hoops-lab/commit/c10d26f056dbaf64eff1265f6aa22f69ba8bbb2e))
* **players:** combine Categories and Luck in one panel ([#288](https://github.com/mccomark21/fantasy-hoops-lab/issues/288)) ([fbf35bc](https://github.com/mccomark21/fantasy-hoops-lab/commit/fbf35bc3ae87c0395b2fd93a0f2c65dc03ef57f0))
* **players:** show minutes and usage trends on the player card ([#319](https://github.com/mccomark21/fantasy-hoops-lab/issues/319)) ([3e5b989](https://github.com/mccomark21/fantasy-hoops-lab/commit/3e5b98977c9ad41db9675acd2fddab5db6a116be)), refs [#318](https://github.com/mccomark21/fantasy-hoops-lab/issues/318)
* **players:** show rotation lanes in the Role panel ([#287](https://github.com/mccomark21/fantasy-hoops-lab/issues/287)) ([d46b34b](https://github.com/mccomark21/fantasy-hoops-lab/commit/d46b34b7338e2fe762fb47d9b1772dd22e8a0399))
* **players:** show tier bars with hot and cold shooting in the Value panel ([#286](https://github.com/mccomark21/fantasy-hoops-lab/issues/286)) ([0eda9d6](https://github.com/mccomark21/fantasy-hoops-lab/commit/0eda9d6fbe79ef47b9ea63fb9b228840d0b81bed))
* **players:** use red for hot and blue for cold in the Luck panel ([#283](https://github.com/mccomark21/fantasy-hoops-lab/issues/283)) ([b686cf6](https://github.com/mccomark21/fantasy-hoops-lab/commit/b686cf6fc847584860e2d7d569ac7ea79b55bc0d))
* put all 9 head-to-head categories in the config ([#297](https://github.com/mccomark21/fantasy-hoops-lab/issues/297)) ([36fad8d](https://github.com/mccomark21/fantasy-hoops-lab/commit/36fad8d1eb56b2554e05d1ae3baec3a6a53633fe)), refs [#290](https://github.com/mccomark21/fantasy-hoops-lab/issues/290)
* **rotation:** count a close only when he plays half of the last 5 minutes ([#282](https://github.com/mccomark21/fantasy-hoops-lab/issues/282)) ([0e982e0](https://github.com/mccomark21/fantasy-hoops-lab/commit/0e982e0d9d4433559862fd73016e7dd80ad67485))
* **trade:** rank trade suggestions by playoff win chance ([#307](https://github.com/mccomark21/fantasy-hoops-lab/issues/307)) ([7746f09](https://github.com/mccomark21/fantasy-hoops-lab/commit/7746f0989b3f4979ef60af8a78680d99a96a70e5))
* **trade:** read the team rosters file ([#306](https://github.com/mccomark21/fantasy-hoops-lab/issues/306)) ([148ccd5](https://github.com/mccomark21/fantasy-hoops-lab/commit/148ccd5d5b9ff8224c996ca9733ff5dbeca546ba))
* **trade:** save the players of every fantasy team to a data file ([#298](https://github.com/mccomark21/fantasy-hoops-lab/issues/298)) ([9a05c5a](https://github.com/mccomark21/fantasy-hoops-lab/commit/9a05c5ae9f53a6b45a69175667fd5611e98335c1))
* **trade:** save the players of every fantasy team to data/team_rosters.csv ([9a05c5a](https://github.com/mccomark21/fantasy-hoops-lab/commit/9a05c5ae9f53a6b45a69175667fd5611e98335c1)), refs [#291](https://github.com/mccomark21/fantasy-hoops-lab/issues/291)


### Bug Fixes

* **players:** keep the tooltip text inside the card ([#325](https://github.com/mccomark21/fantasy-hoops-lab/issues/325)) ([fc9cfcd](https://github.com/mccomark21/fantasy-hoops-lab/commit/fc9cfcddf3301e8e35ddbf88aed59016b8260899))
* **players:** show REB, AST, STL and BLK in the Value tooltip ([#296](https://github.com/mccomark21/fantasy-hoops-lab/issues/296)) ([8eea655](https://github.com/mccomark21/fantasy-hoops-lab/commit/8eea655b835107938c4c30dfebe25c09c7aa4d84)), refs [#295](https://github.com/mccomark21/fantasy-hoops-lab/issues/295)
* **site:** remove the data source names from the pages ([#328](https://github.com/mccomark21/fantasy-hoops-lab/issues/328)) ([ae7f920](https://github.com/mccomark21/fantasy-hoops-lab/commit/ae7f92035e21d23311ffb04de5499e82986aefd9))
* **trade:** show each player you get in one suggestion ([#330](https://github.com/mccomark21/fantasy-hoops-lab/issues/330)) ([aaab8de](https://github.com/mccomark21/fantasy-hoops-lab/commit/aaab8de0cbee938a2d59e3c492e50ba6a61c93a2))
* **trade:** update the untouchable players ([#331](https://github.com/mccomark21/fantasy-hoops-lab/issues/331)) ([2d58c1f](https://github.com/mccomark21/fantasy-hoops-lab/commit/2d58c1fa23afe0a6490498c3a95beed62d059565))


### Documentation

* add a README to each directory ([#313](https://github.com/mccomark21/fantasy-hoops-lab/issues/313)) ([d94c8c8](https://github.com/mccomark21/fantasy-hoops-lab/commit/d94c8c879ec6fddedf12127bee9224a26f14ba6e))
* list every entry in the root README ([bb232d1](https://github.com/mccomark21/fantasy-hoops-lab/commit/bb232d1ee7be4fa6f8d9231d82b82ef485b7edb1))
* restructure the README and add AGENTS.md ([91ec585](https://github.com/mccomark21/fantasy-hoops-lab/commit/91ec5854cd526fb6c6406854c63b2f1eae5c3626)), refs [#308](https://github.com/mccomark21/fantasy-hoops-lab/issues/308)
* **wiki:** add the role trend options of 2026-12-27 ([c0b71a5](https://github.com/mccomark21/fantasy-hoops-lab/commit/c0b71a56067a5fff6f0f90e9cb331d4b8320c22c))
* **wiki:** correct a lesson of the player card redesign ([6fa6092](https://github.com/mccomark21/fantasy-hoops-lab/commit/6fa6092e062b008b9efc0d237bbd21fd32e91359))
* **wiki:** record issue 294 ([b7e3a72](https://github.com/mccomark21/fantasy-hoops-lab/commit/b7e3a72140b2553791549459d5bc3f7f5c96cd65))
* **wiki:** record issues [#322](https://github.com/mccomark21/fantasy-hoops-lab/issues/322) and [#323](https://github.com/mccomark21/fantasy-hoops-lab/issues/323) ([0da9b6b](https://github.com/mccomark21/fantasy-hoops-lab/commit/0da9b6b5a32218c6c981344734236a85c764a989))
* **wiki:** record PR [#319](https://github.com/mccomark21/fantasy-hoops-lab/issues/319) and the rotation log gap ([c924d78](https://github.com/mccomark21/fantasy-hoops-lab/commit/c924d783a204725616a720fbdb1720811b3021c0))
* **wiki:** record PRs 296 to 298 ([6e0061c](https://github.com/mccomark21/fantasy-hoops-lab/commit/6e0061c96208f5a0e3af596c8f7f9140dfbeb984))
* **wiki:** record that [#320](https://github.com/mccomark21/fantasy-hoops-lab/issues/320) already pinned Python 3.11 ([294f327](https://github.com/mccomark21/fantasy-hoops-lab/commit/294f327bf8dbcd110cbbbceb76ced5d1846a5585))
* **wiki:** record that the league has 9 categories ([9c48f18](https://github.com/mccomark21/fantasy-hoops-lab/commit/9c48f1805ef24ba2c64413ece72e279da22c8bd0))
* **wiki:** record the _ctypes Application Control block of 2026-12-27 ([2d779d7](https://github.com/mccomark21/fantasy-hoops-lab/commit/2d779d7eab2f18a6ccf7ebdb1afff92746fe094f))
* **wiki:** record the 9-category trade rerun of 2026-12-13 ([9681c7a](https://github.com/mccomark21/fantasy-hoops-lab/commit/9681c7ace2a3d7650a4fccf856c87fff5e1a00a3))
* **wiki:** record the A2 pick and issue [#318](https://github.com/mccomark21/fantasy-hoops-lab/issues/318) ([8e28783](https://github.com/mccomark21/fantasy-hoops-lab/commit/8e2878373d37350a7ac3253df824ec42982fe96b))
* **wiki:** record the category balance study of 2026-12-13 ([8bbbfb2](https://github.com/mccomark21/fantasy-hoops-lab/commit/8bbbfb2fb74408290ff6b9cf92f0a989d6557238))
* **wiki:** record the color and signal decisions for the role trend ([9a523a1](https://github.com/mccomark21/fantasy-hoops-lab/commit/9a523a1c6f797eb48a60fa661304975ac71f7b14))
* **wiki:** record the end of the run of 2026-12-16 ([7f51bfd](https://github.com/mccomark21/fantasy-hoops-lab/commit/7f51bfda2a51cc4797a974db476974dcd49c22a6))
* **wiki:** record the fix of the plan tests ([f76f8fc](https://github.com/mccomark21/fantasy-hoops-lab/commit/f76f8fcba2b6c4d367b125367637befccb8e37aa))
* **wiki:** record the free-agent playoff run of 2026-12-13 ([c44b5ec](https://github.com/mccomark21/fantasy-hoops-lab/commit/c44b5ec408e4ce6bd77859d61d571178fc0f0518))
* **wiki:** record the IL roster rule and the legal reruns ([14710d4](https://github.com/mccomark21/fantasy-hoops-lab/commit/14710d4341700b87a081ae4aaaaf3e76496a1c52))
* **wiki:** record the live adds check of 2026-12-29 ([5764984](https://github.com/mccomark21/fantasy-hoops-lab/commit/5764984a11ff5e34d8ef7f34de343352b9885e16))
* **wiki:** record the merge block on [#306](https://github.com/mccomark21/fantasy-hoops-lab/issues/306) ([2e25406](https://github.com/mccomark21/fantasy-hoops-lab/commit/2e254068bffa89c804187fb40e38490311ecbf66))
* **wiki:** record the merge of [#307](https://github.com/mccomark21/fantasy-hoops-lab/issues/307) and issue [#310](https://github.com/mccomark21/fantasy-hoops-lab/issues/310) ([e93847d](https://github.com/mccomark21/fantasy-hoops-lab/commit/e93847d93ea71fdf37c4dcc71a8dded662bdfca6))
* **wiki:** record the merge of [#311](https://github.com/mccomark21/fantasy-hoops-lab/issues/311) and issue [#312](https://github.com/mccomark21/fantasy-hoops-lab/issues/312) ([75f2b66](https://github.com/mccomark21/fantasy-hoops-lab/commit/75f2b669a98eeb0c87422e26d7a2aed2aad5b732))
* **wiki:** record the merge of [#314](https://github.com/mccomark21/fantasy-hoops-lab/issues/314) ([4846a4c](https://github.com/mccomark21/fantasy-hoops-lab/commit/4846a4ccd5e5887f5304471a4b3315ffe8e21662))
* **wiki:** record the merge of [#315](https://github.com/mccomark21/fantasy-hoops-lab/issues/315) and the end state ([d51d53c](https://github.com/mccomark21/fantasy-hoops-lab/commit/d51d53c21f4155e3fbd4a44a03a165b85ad230b3))
* **wiki:** record the merge of [#319](https://github.com/mccomark21/fantasy-hoops-lab/issues/319) ([1086366](https://github.com/mccomark21/fantasy-hoops-lab/commit/10863665e663ca74746f57dd94ca03cadc4684af))
* **wiki:** record the merge of the Categories and Luck panel ([3219e25](https://github.com/mccomark21/fantasy-hoops-lab/commit/3219e25b95565526a96090e39897ce8102d5a8e2))
* **wiki:** record the owner decisions and the schedules of 2026-12-13 ([55a9139](https://github.com/mccomark21/fantasy-hoops-lab/commit/55a9139fa511293c5cfbe9a61ed93dc59274b1e8))
* **wiki:** record the owner decisions on [#310](https://github.com/mccomark21/fantasy-hoops-lab/issues/310) and directory READMEs ([d6fbe89](https://github.com/mccomark21/fantasy-hoops-lab/commit/d6fbe8913cec28f08616bd920d782a8e49660b65))
* **wiki:** record the player card redesign of 2026-12-06 ([12a0cca](https://github.com/mccomark21/fantasy-hoops-lab/commit/12a0cca6f21d2d268ffe252ca2c3663fa5315004))
* **wiki:** record the playoff trade run of 2026-12-13 ([efc0dd5](https://github.com/mccomark21/fantasy-hoops-lab/commit/efc0dd5e3b07a81608eede62523c7c88d17773bf))
* **wiki:** record the projections and risk file of 2026-12-07 ([499536c](https://github.com/mccomark21/fantasy-hoops-lab/commit/499536c9eaee14963794c61e5c0139cc05cb80ed))
* **wiki:** record the Python 3.11 venv and the missed Monday task ([7d1c4dd](https://github.com/mccomark21/fantasy-hoops-lab/commit/7d1c4dde6f2949c2f36b503438d5936958ffb7b4))
* **wiki:** record the rebuild of [#315](https://github.com/mccomark21/fantasy-hoops-lab/issues/315) ([c88135a](https://github.com/mccomark21/fantasy-hoops-lab/commit/c88135add910268b8556186934f652f0b74b5c4a))
* **wiki:** record the refresh after the Davis trade ([4728540](https://github.com/mccomark21/fantasy-hoops-lab/commit/47285402a70e98c867f1145a0ccaabcabc2efccc))
* **wiki:** record the removal of the 3-game strips ([41fb23a](https://github.com/mccomark21/fantasy-hoops-lab/commit/41fb23af8768d648d0e0a61fe2028edd05eb8700))
* **wiki:** record the review of [#315](https://github.com/mccomark21/fantasy-hoops-lab/issues/315) ([f68771c](https://github.com/mccomark21/fantasy-hoops-lab/commit/f68771c3053c9f030a01232dab33f249f735c50a))
* **wiki:** record the role trend samples and threshold counts ([0a137eb](https://github.com/mccomark21/fantasy-hoops-lab/commit/0a137ebc1742ccbb0e729f910dd8d5150108a3f0))
* **wiki:** record the rolling baseline samples ([4d41451](https://github.com/mccomark21/fantasy-hoops-lab/commit/4d4145161258df7d412713ed61bbb4edd2b1af8f))
* **wiki:** record the team-aware value prototype of 2026-12-13 ([635251a](https://github.com/mccomark21/fantasy-hoops-lab/commit/635251a32c6a75bc6e401b6764506ba4b233243d))
* **wiki:** record the untouchable players and the 2-for-2 search ([d669bd0](https://github.com/mccomark21/fantasy-hoops-lab/commit/d669bd0bb502f0c88d9b2821ee5e1bdcacc94380))
* **wiki:** record wave 0 of the run of 2026-12-16 ([282e3b9](https://github.com/mccomark21/fantasy-hoops-lab/commit/282e3b9a123ed1947dc6318797ddc19c4ab971e8))
* **wiki:** record wave 1 and the wave 2 plan change ([d58a3ff](https://github.com/mccomark21/fantasy-hoops-lab/commit/d58a3ff2f8bb34db5d913bb32ffb6e62ea55092a))
* **wiki:** remove an unsourced date ([9a63fd8](https://github.com/mccomark21/fantasy-hoops-lab/commit/9a63fd8cb990b1fe1c73db56e5ed52815d8f3f1e))
* **wiki:** start the run of 2026-12-16 ([0a58b17](https://github.com/mccomark21/fantasy-hoops-lab/commit/0a58b17fd0d44c07bbbe166eb695ee071ba92efb))
* **wiki:** start the run page of 2026-12-28 ([ede2484](https://github.com/mccomark21/fantasy-hoops-lab/commit/ede2484b7698c974b39d90b304fc183a0347e2c5))

## [0.2.0](https://github.com/mccomark21/fantasy-hoops-lab/compare/v0.1.1...v0.2.0) (2026-12-07)


### Features

* **players:** show minutes glasses, box plots and luck on the player card ([#275](https://github.com/mccomark21/fantasy-hoops-lab/issues/275)) ([4f7194d](https://github.com/mccomark21/fantasy-hoops-lab/commit/4f7194d76b2fc2ff1fde58edb746e186957fb79e)), closes [#274](https://github.com/mccomark21/fantasy-hoops-lab/issues/274)


### Documentation

* add an animated ASCII Jordan dunk to the README ([#272](https://github.com/mccomark21/fantasy-hoops-lab/issues/272)) ([eea0402](https://github.com/mccomark21/fantasy-hoops-lab/commit/eea04026d07b50cc63d0d37019b56f903cd3d435))

## [0.1.1](https://github.com/mccomark21/fantasy-hoops-lab/compare/v0.1.0...v0.1.1) (2026-12-01)


### Bug Fixes

* list the published tools in PRODUCT.md and fix the stale trade claim ([#267](https://github.com/mccomark21/fantasy-hoops-lab/issues/267)) ([f4bd76b](https://github.com/mccomark21/fantasy-hoops-lab/commit/f4bd76b7ee0d1936d11129f02e89deed73b01650)), closes [#265](https://github.com/mccomark21/fantasy-hoops-lab/issues/265)


### Documentation

* take the screenshots again after the publish of 2026-11-30 ([#270](https://github.com/mccomark21/fantasy-hoops-lab/issues/270)) ([288bb4a](https://github.com/mccomark21/fantasy-hoops-lab/commit/288bb4a82637e6989005f2d1d1b2528b4cd15b9f))
