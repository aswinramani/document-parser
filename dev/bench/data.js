window.BENCHMARK_DATA = {
  "lastUpdate": 1797355769877,
  "repoUrl": "https://github.com/aswinramani/document-parser",
  "entries": {
    "Parse benchmarks (ubuntu-latest runner)": [
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "f43966025acbaff1148eb79cf5fece84e62aeb10",
          "message": "day34: update benchmark worflow (#50)",
          "timestamp": "2026-11-09T00:46:59+05:30",
          "tree_id": "1674a7ee5d8925562b932551670ed986932ca375",
          "url": "https://github.com/aswinramani/document-parser/commit/f43966025acbaff1148eb79cf5fece84e62aeb10"
        },
        "date": 1794165632366,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 350823,
            "range": "± 1652",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 327165,
            "range": "± 1759",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3296076,
            "range": "± 27470",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3056208,
            "range": "± 21959",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 16908812,
            "range": "± 313152",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 15484990,
            "range": "± 269927",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 34995266,
            "range": "± 636379",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 32267385,
            "range": "± 937945",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 92027599,
            "range": "± 1019670",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 85548652,
            "range": "± 828004",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 187239846,
            "range": "± 3073337",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 174152414,
            "range": "± 1448186",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "distinct": true,
          "id": "e50af0c1ae63eaeacf5c2a6d90586d2f102a91aa",
          "message": "day35: update readme",
          "timestamp": "2026-11-09T19:09:06+05:30",
          "tree_id": "e985296aecce34af53a3299a4b303aade7560e65",
          "url": "https://github.com/aswinramani/document-parser/commit/e50af0c1ae63eaeacf5c2a6d90586d2f102a91aa"
        },
        "date": 1794231765578,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 333396,
            "range": "± 2385",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 325601,
            "range": "± 2236",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3209389,
            "range": "± 55503",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3018456,
            "range": "± 17028",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 15822608,
            "range": "± 553719",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 14946825,
            "range": "± 41896",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 31715577,
            "range": "± 190890",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 29899738,
            "range": "± 1249373",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 83959441,
            "range": "± 1167319",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 77409962,
            "range": "± 4081688",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 177066145,
            "range": "± 835329",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 165640865,
            "range": "± 3131301",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "f019cad002ba2a2ce4cbf7159ee77d9c4108b240",
          "message": "add agent rules (#51)\n\n* day36: add AGENTS.md and CLAUDE.md agent rules\n\n* day36: add expected FHIR Condition fixture and serde_json dev-dependency",
          "timestamp": "2026-11-27T22:57:15+05:30",
          "tree_id": "bbd64c3c79be33cebfdff623324302da7f1e4f82",
          "url": "https://github.com/aswinramani/document-parser/commit/f019cad002ba2a2ce4cbf7159ee77d9c4108b240"
        },
        "date": 1795800648101,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 299364,
            "range": "± 1979",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 298293,
            "range": "± 1117",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 2956180,
            "range": "± 103299",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2788693,
            "range": "± 15365",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 14703549,
            "range": "± 76565",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 13767083,
            "range": "± 63763",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 30108754,
            "range": "± 336579",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 28407013,
            "range": "± 670628",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 81207701,
            "range": "± 408467",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 81191302,
            "range": "± 841912",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 163618371,
            "range": "± 747472",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 164008097,
            "range": "± 1463455",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "49699333+dependabot[bot]@users.noreply.github.com",
            "name": "dependabot[bot]",
            "username": "dependabot[bot]"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "31f938971382387c5b485d142a1ed4902da07682",
          "message": "build(deps): bump github/codeql-action from 4.39.1 to 4.39.3 (#48)\n\nBumps [github/codeql-action](https://github.com/github/codeql-action) from 4.39.1 to 4.39.3.\n- [Release notes](https://github.com/github/codeql-action/releases)\n- [Changelog](https://github.com/github/codeql-action/blob/main/CHANGELOG.md)\n- [Commits](https://github.com/github/codeql-action/compare/v4.39.1...v4.39.3)\n\n---\nupdated-dependencies:\n- dependency-name: github/codeql-action\n  dependency-version: 4.39.3\n  dependency-type: direct:production\n  update-type: version-update:semver-patch\n...\n\nSigned-off-by: dependabot[bot] <support@github.com>\nCo-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>",
          "timestamp": "2026-11-27T23:03:02+05:30",
          "tree_id": "ace120b925cb1e83595938dfe5f16888f98e40ea",
          "url": "https://github.com/aswinramani/document-parser/commit/31f938971382387c5b485d142a1ed4902da07682"
        },
        "date": 1795801001379,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 354289,
            "range": "± 1676",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 319169,
            "range": "± 3078",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3323490,
            "range": "± 31024",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3053765,
            "range": "± 16255",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 16963197,
            "range": "± 294285",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 15523380,
            "range": "± 210811",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 36625685,
            "range": "± 891949",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 33192470,
            "range": "± 630486",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 93303811,
            "range": "± 3071051",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 85735954,
            "range": "± 822807",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 187476873,
            "range": "± 4893609",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 171813758,
            "range": "± 2699184",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "1e0537b0b23c248cd0310ff03a04ec2bb2e79aef",
          "message": "day36: init mcp-server workspace skeleton (#52)\n\n* day36: init mcp-server workspace skeleton\n\n* day36: document MCP server in AGENTS.md and register it in .mcp.json\n\n* day36: run tests and clippy across the whole workspace",
          "timestamp": "2026-11-27T23:38:01+05:30",
          "tree_id": "12fc8c86589ce5c7c2bd55296a3bece86a2ae2b0",
          "url": "https://github.com/aswinramani/document-parser/commit/1e0537b0b23c248cd0310ff03a04ec2bb2e79aef"
        },
        "date": 1795803105155,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 387724,
            "range": "± 3230",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 382278,
            "range": "± 4235",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3734866,
            "range": "± 19681",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3508387,
            "range": "± 21745",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 18689076,
            "range": "± 389328",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 17604114,
            "range": "± 115351",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 39108664,
            "range": "± 1613046",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 36636063,
            "range": "± 654420",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 102748138,
            "range": "± 1201349",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 95054652,
            "range": "± 2607448",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 205561312,
            "range": "± 3656531",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 190339088,
            "range": "± 1032581",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "ffee422092b1c87f083737ef01e8ed7f75a2c782",
          "message": "day 37: Init Fhir service (#53)\n\n* day37: init fhir module\n\n* day37: add fhir data types using structs and their tests\n\n* day37: init condition struct with fixture test\n\n* day37: init oid to uri mapping and test\n\n* day37: add hl7_time_to_fhir date conversion\n\n* day37: add clinical status mapping",
          "timestamp": "2026-11-28T13:10:43+05:30",
          "tree_id": "e228e694442d1a5402ad67f79e6abcbc85ccfb24",
          "url": "https://github.com/aswinramani/document-parser/commit/ffee422092b1c87f083737ef01e8ed7f75a2c782"
        },
        "date": 1795851822374,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 228649,
            "range": "± 10085",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 223178,
            "range": "± 4052",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 2307480,
            "range": "± 52618",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2181787,
            "range": "± 130569",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 12654668,
            "range": "± 590897",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 10998434,
            "range": "± 864917",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 26744296,
            "range": "± 2349576",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 24318950,
            "range": "± 513550",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 68462034,
            "range": "± 1784029",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 61124634,
            "range": "± 1070690",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 133097668,
            "range": "± 6992304",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 121972790,
            "range": "± 3285600",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "9601f37db2ee14f5862a110c182b0e8b5ed67c61",
          "message": "day37: update README and AGENTS.md, rename the tests workflow (#54)\n\n* day37: update README and AGENTS.md, rename the tests workflow\n\n* day37: update AGENTS.md",
          "timestamp": "2026-11-28T13:35:19+05:30",
          "tree_id": "9293e81a12b2859c36e971dcd51b381ac28ec5cc",
          "url": "https://github.com/aswinramani/document-parser/commit/9601f37db2ee14f5862a110c182b0e8b5ed67c61"
        },
        "date": 1795853313753,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 247705,
            "range": "± 9434",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 240425,
            "range": "± 3184",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 2431952,
            "range": "± 35982",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2185041,
            "range": "± 63525",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 12592921,
            "range": "± 732862",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 11108673,
            "range": "± 751954",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 27670909,
            "range": "± 2544907",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 24942071,
            "range": "± 2118281",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 72615752,
            "range": "± 3680302",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 65411728,
            "range": "± 1143924",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 143870103,
            "range": "± 6428421",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 129036266,
            "range": "± 5717249",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "4f2fdbf228647721c0703e760ee80cc24a0dafe8",
          "message": "day38: add readmission analysis (#58)",
          "timestamp": "2026-12-09T21:50:05+05:30",
          "tree_id": "cf075ba9d8e02b2af0a06b1de22afe49bbefd373",
          "url": "https://github.com/aswinramani/document-parser/commit/4f2fdbf228647721c0703e760ee80cc24a0dafe8"
        },
        "date": 1796833429514,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 294675,
            "range": "± 5388",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 285213,
            "range": "± 4507",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 2861407,
            "range": "± 92513",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2694112,
            "range": "± 13821",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 14081395,
            "range": "± 50118",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 13238347,
            "range": "± 77656",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 28636210,
            "range": "± 432923",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 27337953,
            "range": "± 609609",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 78451305,
            "range": "± 579103",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 78724509,
            "range": "± 1309612",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 156099190,
            "range": "± 731831",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 160430524,
            "range": "± 1705892",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "1ea3cb7f7145e7003e5810460a03edc25b7ed352",
          "message": "day 38: update agents (#59)\n\n* day38: add agents\n\n* day38: update gitignore and agents md file",
          "timestamp": "2026-12-09T22:25:32+05:30",
          "tree_id": "d136f1967bd6b1fc169447d2665617343b2e16fb",
          "url": "https://github.com/aswinramani/document-parser/commit/1ea3cb7f7145e7003e5810460a03edc25b7ed352"
        },
        "date": 1796835559591,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 349440,
            "range": "± 5512",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 318581,
            "range": "± 5645",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3293877,
            "range": "± 76668",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2989262,
            "range": "± 15409",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 18183196,
            "range": "± 425449",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 16712359,
            "range": "± 412667",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 37501530,
            "range": "± 1061413",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 34088147,
            "range": "± 1428018",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 93407331,
            "range": "± 2401252",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 86079037,
            "range": "± 855352",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 185495856,
            "range": "± 1082433",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 171951299,
            "range": "± 1377060",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "1547ca8e9fa6efd9f5a60b525bedc0937c6e1732",
          "message": "day39: update readmission config (#60)",
          "timestamp": "2026-12-10T22:52:07+05:30",
          "tree_id": "532e8a50acfbd0b85ba662355f476250bb0bc624",
          "url": "https://github.com/aswinramani/document-parser/commit/1547ca8e9fa6efd9f5a60b525bedc0937c6e1732"
        },
        "date": 1796923554005,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 338953,
            "range": "± 16811",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 313626,
            "range": "± 6287",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3227028,
            "range": "± 28909",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3001541,
            "range": "± 12034",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 16450701,
            "range": "± 536113",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 15174340,
            "range": "± 159375",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 35038078,
            "range": "± 1145835",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 32794285,
            "range": "± 554922",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 91381931,
            "range": "± 592331",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 84673447,
            "range": "± 3167385",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 183306393,
            "range": "± 858914",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 170567634,
            "range": "± 1367100",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "82b1ac56bd4aba8f8d17b166184fa2761b24457d",
          "message": "day39: update docs (#61)",
          "timestamp": "2026-12-10T22:59:21+05:30",
          "tree_id": "faaead592ec543e385c86f67bf7e951544cfa165",
          "url": "https://github.com/aswinramani/document-parser/commit/82b1ac56bd4aba8f8d17b166184fa2761b24457d"
        },
        "date": 1796924008216,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 446678,
            "range": "± 4430",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 405320,
            "range": "± 3125",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 4224771,
            "range": "± 232308",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3792457,
            "range": "± 121066",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 21203425,
            "range": "± 234264",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 20074151,
            "range": "± 980702",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 46547274,
            "range": "± 1432053",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 42562808,
            "range": "± 1872407",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 115875810,
            "range": "± 3799217",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 106421447,
            "range": "± 5177454",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 233067271,
            "range": "± 3681370",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 213782377,
            "range": "± 4770623",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "49699333+dependabot[bot]@users.noreply.github.com",
            "name": "dependabot[bot]",
            "username": "dependabot[bot]"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "f5bb7b50d2568b341c190dff49c5580458f2770b",
          "message": "build(deps): bump github/codeql-action from 4.39.3 to 4.39.6 (#62)\n\nBumps [github/codeql-action](https://github.com/github/codeql-action) from 4.39.3 to 4.39.6.\n- [Release notes](https://github.com/github/codeql-action/releases)\n- [Changelog](https://github.com/github/codeql-action/blob/main/CHANGELOG.md)\n- [Commits](https://github.com/github/codeql-action/compare/v4.39.3...v4.39.6)\n\n---\nupdated-dependencies:\n- dependency-name: github/codeql-action\n  dependency-version: 4.39.6\n  dependency-type: direct:production\n  update-type: version-update:semver-patch\n...\n\nSigned-off-by: dependabot[bot] <support@github.com>\nCo-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>",
          "timestamp": "2026-12-13T13:48:58+05:30",
          "tree_id": "1cd24fe80bc0ed55b6f4753aeb12f1fdc5be2cf8",
          "url": "https://github.com/aswinramani/document-parser/commit/f5bb7b50d2568b341c190dff49c5580458f2770b"
        },
        "date": 1797150162803,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 345635,
            "range": "± 6202",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 320791,
            "range": "± 10886",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3256838,
            "range": "± 82805",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2963679,
            "range": "± 22424",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 18634014,
            "range": "± 535793",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 16922858,
            "range": "± 271381",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 37312156,
            "range": "± 648291",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 34139336,
            "range": "± 523751",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 91448341,
            "range": "± 900926",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 85359929,
            "range": "± 1814520",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 186237608,
            "range": "± 1608138",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 171222625,
            "range": "± 3189707",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "49699333+dependabot[bot]@users.noreply.github.com",
            "name": "dependabot[bot]",
            "username": "dependabot[bot]"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "0b67d5a09a93d8c546de08470351d7017012f3f4",
          "message": "build(deps): bump cryptography from 50.0.2 to 51.0.1 in /scripts (#63)\n\nBumps [cryptography](https://github.com/pyca/cryptography) from 50.0.2 to 51.0.1.\n- [Changelog](https://github.com/pyca/cryptography/blob/main/CHANGELOG.rst)\n- [Commits](https://github.com/pyca/cryptography/compare/50.0.2...51.0.1)\n\n---\nupdated-dependencies:\n- dependency-name: cryptography\n  dependency-version: 51.0.1\n  dependency-type: direct:production\n  update-type: version-update:semver-major\n...\n\nSigned-off-by: dependabot[bot] <support@github.com>\nCo-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>",
          "timestamp": "2026-12-13T14:25:43+05:30",
          "tree_id": "27b045c92b911da502fa4c81aef0d74f32a1337c",
          "url": "https://github.com/aswinramani/document-parser/commit/0b67d5a09a93d8c546de08470351d7017012f3f4"
        },
        "date": 1797152368060,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 346785,
            "range": "± 2323",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 318207,
            "range": "± 2274",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3258452,
            "range": "± 19164",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2991978,
            "range": "± 15829",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 16466926,
            "range": "± 164205",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 15147562,
            "range": "± 109732",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 35429134,
            "range": "± 1111982",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 31070717,
            "range": "± 317064",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 91062860,
            "range": "± 880966",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 83803559,
            "range": "± 2452952",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 186039812,
            "range": "± 1546276",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 171189368,
            "range": "± 1573728",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "49699333+dependabot[bot]@users.noreply.github.com",
            "name": "dependabot[bot]",
            "username": "dependabot[bot]"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "b83e4131d2116b9d6479cfd5427623e83476d214",
          "message": "build(deps): bump serde from 1.0.229 to 1.0.230 (#64)\n\nBumps [serde](https://github.com/serde-rs/serde) from 1.0.229 to 1.0.230.\n- [Release notes](https://github.com/serde-rs/serde/releases)\n- [Commits](https://github.com/serde-rs/serde/compare/v1.0.229...v1.0.230)\n\n---\nupdated-dependencies:\n- dependency-name: serde\n  dependency-version: 1.0.230\n  dependency-type: direct:production\n  update-type: version-update:semver-patch\n...\n\nSigned-off-by: dependabot[bot] <support@github.com>\nCo-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>",
          "timestamp": "2026-12-13T14:32:22+05:30",
          "tree_id": "e9ecd8bee69fa969b8ed39d2c807f289acf6a657",
          "url": "https://github.com/aswinramani/document-parser/commit/b83e4131d2116b9d6479cfd5427623e83476d214"
        },
        "date": 1797152728424,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 245563,
            "range": "± 5053",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 228103,
            "range": "± 5637",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 2368703,
            "range": "± 162761",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2118670,
            "range": "± 50466",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 13548918,
            "range": "± 1706930",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 11654804,
            "range": "± 872502",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 27552680,
            "range": "± 2235322",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 24381469,
            "range": "± 2002380",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 70195720,
            "range": "± 4555463",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 60546903,
            "range": "± 2105479",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 137741857,
            "range": "± 5847625",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 123689607,
            "range": "± 7728812",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "49699333+dependabot[bot]@users.noreply.github.com",
            "name": "dependabot[bot]",
            "username": "dependabot[bot]"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "6de8afc86ec6a01b5ea6667c47db2197db5f7cb0",
          "message": "build(deps): bump rmcp from 3.12.0 to 3.13.0 (#65)\n\nBumps [rmcp](https://github.com/modelcontextprotocol/rust-sdk) from 3.12.0 to 3.13.0.\n- [Release notes](https://github.com/modelcontextprotocol/rust-sdk/releases)\n- [Changelog](https://github.com/modelcontextprotocol/rust-sdk/blob/main/release-plz.toml)\n- [Commits](https://github.com/modelcontextprotocol/rust-sdk/compare/rmcp-v3.12.0...rmcp-v3.13.0)\n\n---\nupdated-dependencies:\n- dependency-name: rmcp\n  dependency-version: 3.13.0\n  dependency-type: direct:production\n  update-type: version-update:semver-minor\n...\n\nSigned-off-by: dependabot[bot] <support@github.com>\nCo-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>",
          "timestamp": "2026-12-13T14:39:09+05:30",
          "tree_id": "b63e3348ecbda2940e9b20e478c03e2e96d094bb",
          "url": "https://github.com/aswinramani/document-parser/commit/6de8afc86ec6a01b5ea6667c47db2197db5f7cb0"
        },
        "date": 1797153161704,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 350490,
            "range": "± 1679",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 324561,
            "range": "± 1499",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3267755,
            "range": "± 39143",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3007569,
            "range": "± 16147",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 16352350,
            "range": "± 73178",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 15125269,
            "range": "± 67326",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 35824594,
            "range": "± 1320619",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 32517108,
            "range": "± 363583",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 91175860,
            "range": "± 926952",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 85793323,
            "range": "± 3001806",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 184031048,
            "range": "± 1240078",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 170744082,
            "range": "± 665754",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "b48b22fb3c849fd18e87f844f91c63063499caa4",
          "message": "day40: add idiom agent and update documentation (#66)",
          "timestamp": "2026-12-13T22:45:25+05:30",
          "tree_id": "6fa545fd2ae3a938e4468ed48ea0a46c12afa6be",
          "url": "https://github.com/aswinramani/document-parser/commit/b48b22fb3c849fd18e87f844f91c63063499caa4"
        },
        "date": 1797182340456,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 324966,
            "range": "± 10051",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 310319,
            "range": "± 2357",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3113195,
            "range": "± 26366",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2885518,
            "range": "± 92214",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 16704985,
            "range": "± 327480",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 16991619,
            "range": "± 692037",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 35180646,
            "range": "± 1356122",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 36466383,
            "range": "± 765969",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 88746341,
            "range": "± 2555393",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 93058089,
            "range": "± 1939368",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 177611258,
            "range": "± 4259734",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 185927842,
            "range": "± 3089124",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "noreply@github.com",
            "name": "GitHub",
            "username": "web-flow"
          },
          "distinct": true,
          "id": "98831cb2981b349bb3ecb7e7d685d8e3263844b8",
          "message": "day40: add code coversion in fhir condition from a parsed problem (#67)",
          "timestamp": "2026-12-13T23:36:11+05:30",
          "tree_id": "d7ff0a98f5c738b53908ee3abe0599766520d3cd",
          "url": "https://github.com/aswinramani/document-parser/commit/98831cb2981b349bb3ecb7e7d685d8e3263844b8"
        },
        "date": 1797185400639,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 397792,
            "range": "± 6687",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 390087,
            "range": "± 4185",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3822491,
            "range": "± 36554",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 3550569,
            "range": "± 34620",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 20827455,
            "range": "± 443636",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 19392578,
            "range": "± 287794",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 42357910,
            "range": "± 592432",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 38930331,
            "range": "± 415837",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 105712062,
            "range": "± 863720",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 97611351,
            "range": "± 1000279",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 211913845,
            "range": "± 5299226",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 194933665,
            "range": "± 2214566",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "distinct": true,
          "id": "a106de1745ebba35b98845b112af70d4966b677a",
          "message": "day 41: init fhir problems",
          "timestamp": "2026-12-14T23:57:29+05:30",
          "tree_id": "c5854068c304ae8c2790b76ab56f066f001bcbaf",
          "url": "https://github.com/aswinramani/document-parser/commit/a106de1745ebba35b98845b112af70d4966b677a"
        },
        "date": 1797273078607,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 325861,
            "range": "± 1587",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 310024,
            "range": "± 5999",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 3144135,
            "range": "± 185657",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2908368,
            "range": "± 48804",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 15554100,
            "range": "± 465773",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 14490623,
            "range": "± 131668",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 31219752,
            "range": "± 974432",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 28976527,
            "range": "± 803894",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 86097510,
            "range": "± 2567929",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 79188919,
            "range": "± 2565948",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 176189410,
            "range": "± 3164001",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 161026754,
            "range": "± 2957030",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "distinct": true,
          "id": "f581dcdd496ea0bc5d17c0d6530a4d79ba7f3b79",
          "message": "day 41: update handling hl7 time formats and add problems section tests",
          "timestamp": "2026-12-15T00:28:27+05:30",
          "tree_id": "8213b2f5c4136f7433682da8a00a7302198fe431",
          "url": "https://github.com/aswinramani/document-parser/commit/f581dcdd496ea0bc5d17c0d6530a4d79ba7f3b79"
        },
        "date": 1797274945091,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 290246,
            "range": "± 2962",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 284320,
            "range": "± 1230",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 2839930,
            "range": "± 100298",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2664751,
            "range": "± 17299",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 14081962,
            "range": "± 108180",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 13197218,
            "range": "± 376998",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 28721527,
            "range": "± 683772",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 29622919,
            "range": "± 1245485",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 78915860,
            "range": "± 401658",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 79819847,
            "range": "± 673538",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 158124019,
            "range": "± 993632",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 159855204,
            "range": "± 966350",
            "unit": "ns/iter"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "committer": {
            "email": "aswinramani5@gmail.com",
            "name": "Aswin Ramani",
            "username": "aswinramani"
          },
          "distinct": true,
          "id": "2deac19f4fdc51810a509e5a3b58beb7ab32ea40",
          "message": "day 42: add fhir sample test files",
          "timestamp": "2026-12-15T22:55:18+05:30",
          "tree_id": "de62d71aeb4e26b18b753648f830d8b19ff55478",
          "url": "https://github.com/aswinramani/document-parser/commit/2deac19f4fdc51810a509e5a3b58beb7ab32ea40"
        },
        "date": 1797355769207,
        "tool": "cargo",
        "benches": [
          {
            "name": "parse/normal_100kb/path",
            "value": 294774,
            "range": "± 2996",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_100kb/memory",
            "value": 284097,
            "range": "± 1528",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/path",
            "value": 2853689,
            "range": "± 58800",
            "unit": "ns/iter"
          },
          {
            "name": "parse/normal_1mb/memory",
            "value": 2692398,
            "range": "± 16956",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/path",
            "value": 14713907,
            "range": "± 193036",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_5mb/memory",
            "value": 13711781,
            "range": "± 461220",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/path",
            "value": 30942858,
            "range": "± 892487",
            "unit": "ns/iter"
          },
          {
            "name": "parse/medium_10mb/memory",
            "value": 30232931,
            "range": "± 655454",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/path",
            "value": 79282456,
            "range": "± 465823",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_25mb/memory",
            "value": 78756398,
            "range": "± 988910",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/path",
            "value": 159276850,
            "range": "± 652580",
            "unit": "ns/iter"
          },
          {
            "name": "parse/big_50mb/memory",
            "value": 158440466,
            "range": "± 2068703",
            "unit": "ns/iter"
          }
        ]
      }
    ]
  }
}