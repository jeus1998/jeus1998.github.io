---
layout: post
title: "불 - 5427"
date: 2026-12-24 19:26:34 +0900
permalink: /coding-test/posts/boj-5427/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold IV"]
description: "백준 5427번 문제 풀이 (Gold IV)"
coding_test_id: "boj-5427"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/5427.%E2%80%85%EB%B6%88) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/5427.%E2%80%85%EB%B6%88/%EB%B6%88.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>상근이는 빈 공간과 벽으로 이루어진 건물에 갇혀있다. 건물의 일부에는 불이 났고, 상근이는 출구를 향해 뛰고 있다.</p>

<p>매 초마다, 불은 동서남북 방향으로 인접한 빈 공간으로 퍼져나간다. 벽에는 불이 붙지 않는다. 상근이는 동서남북 인접한 칸으로 이동할 수 있으며, 1초가 걸린다. 상근이는 벽을 통과할 수 없고, 불이 옮겨진 칸 또는 이제 불이 붙으려는 칸으로 이동할 수 없다. 상근이가 있는 칸에 불이 옮겨옴과 동시에 다른 칸으로 이동할 수 있다.</p>

<p>빌딩의 지도가 주어졌을 때, 얼마나 빨리 빌딩을 탈출할 수 있는지 구하는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫째 줄에 테스트 케이스의 개수가 주어진다. 테스트 케이스는 최대 100개이다.</p>

<p>각 테스트 케이스의 첫째 줄에는 빌딩 지도의 너비와 높이 w와 h가 주어진다. (1 ≤ w,h ≤ 1000)</p>

<p>다음 h개 줄에는 w개의 문자, 빌딩의 지도가 주어진다.</p>

<ul>
<li>'.': 빈 공간</li>
<li>'#': 벽</li>
<li>'@': 상근이의 시작 위치</li>
<li>'*': 불</li>
</ul>

<p>각 지도에 @의 개수는 하나이다.</p>

### 출력 

 <p>각 테스트 케이스마다 빌딩을 탈출하는데 가장 빠른 시간을 출력한다. 빌딩을 탈출할 수 없는 경우에는 "IMPOSSIBLE"을 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	static final int [] arx = {-1,1,0,0};
	static final int [] ary = {0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		int t = Integer.parseInt(br.readLine()); // 테스트 케이스 개수
		var sb = new StringBuilder();
		while (t-- > 0) {
			int min = Integer.MAX_VALUE;
			var st = new StringTokenizer(br.readLine());
			int m = Integer.parseInt(st.nextToken());
			int n = Integer.parseInt(st.nextToken());
			int[][] fire = new int[n][m];
			int[][] move = new int[n][m];
			Queue<int[]> fq = new LinkedList<>();
			Queue<int[]> mq = new LinkedList<>();
			for(int i = 0; i < n; i++) {
				String line = br.readLine();
				for(int j = 0; j < m; j++) {
					fire[i][j] = Integer.MAX_VALUE;
					move[i][j] = Integer.MAX_VALUE;
					char cur = line.charAt(j);
					if(cur == '.') continue;
					if(cur == '#') {
						fire[i][j] = -1;
						move[i][j] = -1;
						continue;
					}
					if(cur == '*') {
						fire[i][j] = 0;
						fq.add(new int[] {i, j});
						continue;
					}
					move[i][j] = 0;
					mq.add(new int[] {i, j});
				}
			}
			while(!fq.isEmpty()) {
				int [] cur = fq.poll();
				int x = cur[0];
				int y = cur[1];
				for(int i = 0; i < 4; i++) {
					int nx = x + arx[i];
					int ny = y + ary[i];
					if(nx < 0 || ny < 0 || nx >= n || ny >= m) continue;
					if(fire[nx][ny] == -1) continue;
					if(fire[x][y] + 1 >= fire[nx][ny]) continue;
					fire[nx][ny] = fire[x][y] + 1;
					fq.add(new int[] {nx, ny});
				}
			}
			while (!mq.isEmpty()) {
				int [] cur = mq.poll();
				int x = cur[0];
				int y = cur[1];
				for(int i = 0; i < 4; i++) {
					int nx = x + arx[i];
					int ny = y + ary[i];
					if(nx < 0 || ny < 0 || nx >= n || ny >= m) continue;
					if(move[nx][ny] == -1) continue;
					if(move[nx][ny] + 1 >= move[x][y]) continue;
					if(fire[nx][ny] <= move[x][y] + 1) continue;
					move[nx][ny] = move[x][y] + 1;
					mq.add(new int[] {nx, ny});
				}
			}
			for(int i = 0; i < n; i++) {
				for(int j = 0; j < m; j++) {
					if(i == 0 || i == n - 1 || j == 0 || j == m - 1) {
						if(move[i][j] == -1) continue;
						min = Math.min(min, move[i][j]);
					}
				}
			}
			if(min == Integer.MAX_VALUE) sb.append("IMPOSSIBLE");
			else sb.append(min + 1);
			sb.append("\n");
		}
		System.out.println(sb);
	}
}
```
