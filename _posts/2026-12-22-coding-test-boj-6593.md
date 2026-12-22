---
layout: post
title: "상범 빌딩 - 6593"
date: 2026-12-22 14:01:30 +0900
permalink: /coding-test/posts/boj-6593/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold V"]
description: "백준 6593번 문제 풀이 (Gold V)"
coding_test_id: "boj-6593"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/6593.%E2%80%85%EC%83%81%EB%B2%94%E2%80%85%EB%B9%8C%EB%94%A9) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/6593.%E2%80%85%EC%83%81%EB%B2%94%E2%80%85%EB%B9%8C%EB%94%A9/%EC%83%81%EB%B2%94%E2%80%85%EB%B9%8C%EB%94%A9.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>당신은 상범 빌딩에 갇히고 말았다. 여기서 탈출하는 가장 빠른 길은 무엇일까? 상범 빌딩은 각 변의 길이가 1인 정육면체(단위 정육면체)로 이루어져있다. 각 정육면체는 금으로 이루어져 있어 지나갈 수 없거나, 비어있어서 지나갈 수 있게 되어있다. 당신은 각 칸에서 인접한 6개의 칸(동,서,남,북,상,하)으로 1분의 시간을 들여 이동할 수 있다. 즉, 대각선으로 이동하는 것은 불가능하다. 그리고 상범 빌딩의 바깥면도 모두 금으로 막혀있어 출구를 통해서만 탈출할 수 있다.</p>

<p>당신은 상범 빌딩을 탈출할 수 있을까? 만약 그렇다면 얼마나 걸릴까?</p>

### 입력 

 <p>입력은 여러 개의 테스트 케이스로 이루어지며, 각 테스트 케이스는 세 개의 정수 L, R, C로 시작한다.&nbsp;L(1 ≤ L ≤ 30)은 상범 빌딩의 층 수이다.&nbsp;R(1 ≤ R ≤ 30)과 C(1 ≤ C ≤ 30)는 상범 빌딩의 한 층의 행과 열의 개수를 나타낸다.</p>

<p>그 다음 각 줄이 C개의 문자로 이루어진 R개의 행이 L번 주어진다. 각 문자는 상범 빌딩의 한 칸을 나타낸다. 금으로 막혀있어 지나갈 수 없는 칸은 '#'으로 표현되고, 비어있는 칸은 '.'으로 표현된다. 당신의 시작 지점은 'S'로 표현되고, 탈출할 수 있는 출구는 'E'로 표현된다. 각 층 사이에는 빈 줄이 있으며, 입력의 끝은 L, R, C가 모두 0으로 표현된다. 시작 지점과 출구는 항상 하나만 있다.</p>

### 출력 

 <p>각 빌딩에 대해 한 줄씩 답을 출력한다. 만약 당신이 탈출할 수 있다면 다음과 같이 출력한다.</p>

<blockquote>Escaped in x minute(s).</blockquote>

<p>여기서 x는 상범 빌딩을 탈출하는 데에 필요한 최단 시간이다.</p>

<p>만일 탈출이 불가능하다면, 다음과 같이 출력한다.</p>

<blockquote>Trapped!</blockquote>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private final static int [] arx = {0,0,-1,1,0,0};
	private final static int [] ary = {-1,1,0,0,0,0};
	private final static int [] arz = {0,0,0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var sb = new StringBuilder();
		while(true) {
			var st = new StringTokenizer(br.readLine());
			int l = Integer.parseInt(st.nextToken()); // z
			int r = Integer.parseInt(st.nextToken()); // x
			int c = Integer.parseInt(st.nextToken()); // y
			if(l == 0 && r == 0 && c == 0) break;
			int[][][] map = new int[l][r][c];
			int sz = 0, sx = 0, sy = 0;
			int ez = 0, ex = 0, ey = 0;
			for(int i = 0; i < l; i++) {
				for(int j = 0; j < r; j++) {
					char[] input = br.readLine().toCharArray();
					for(int k = 0; k < c; k++) {
						if(input[k] == 'S') {
							sz = i; sx = j; sy = k;
							continue;
						}
						if(input[k] == 'E') {
							ez = i; ex = j; ey = k;
						}
						if(input[k] == '#') {
							map[i][j][k] = -1;
							continue;
						}
						map[i][j][k] = Integer.MAX_VALUE / 2;
					}
				}
				br.readLine();
			}
			Queue<int[]> queue = new LinkedList<>();
			queue.add(new int[]{sz, sx, sy});
			map[sz][sx][sy] = 0;
			while(!queue.isEmpty()) {
				int [] cur = queue.poll();
				for(int i = 0; i < 6; i++) {
					int nz = cur[0] + arx[i];
					int nx = cur[1] + ary[i];
					int ny = cur[2] + arz[i];
					if(nx < 0 || ny < 0 || nz < 0 || nz >= l || nx >= r || ny >= c) continue;
					if(map[nz][nx][ny] == -1) continue;
					if(map[nz][nx][ny] <= map[cur[0]][cur[1]][cur[2]] + 1) continue;
					map[nz][nx][ny] = map[cur[0]][cur[1]][cur[2]] + 1;
					queue.add(new int[]{nz, nx, ny});
				}
			}
			if(map[ez][ex][ey] == Integer.MAX_VALUE / 2) sb.append("Trapped!");
			else sb.append("Escaped in ").append(map[ez][ex][ey]).append(" minute(s).");
			sb.append("\n");
		}
		System.out.println(sb);
	}
}
```
