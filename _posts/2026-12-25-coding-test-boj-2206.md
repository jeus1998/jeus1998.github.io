---
layout: post
title: "벽 부수고 이동하기 - 2206"
date: 2026-12-25 17:55:45 +0900
permalink: /coding-test/posts/boj-2206/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold III"]
description: "백준 2206번 문제 풀이 (Gold III)"
coding_test_id: "boj-2206"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/2206.%E2%80%85%EB%B2%BD%E2%80%85%EB%B6%80%EC%88%98%EA%B3%A0%E2%80%85%EC%9D%B4%EB%8F%99%ED%95%98%EA%B8%B0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/2206.%E2%80%85%EB%B2%BD%E2%80%85%EB%B6%80%EC%88%98%EA%B3%A0%E2%80%85%EC%9D%B4%EB%8F%99%ED%95%98%EA%B8%B0/%EB%B2%BD%E2%80%85%EB%B6%80%EC%88%98%EA%B3%A0%E2%80%85%EC%9D%B4%EB%8F%99%ED%95%98%EA%B8%B0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>N×M의 행렬로 표현되는 맵이 있다. 맵에서 0은 이동할 수 있는 곳을 나타내고, 1은 이동할 수 없는 벽이 있는 곳을 나타낸다. 당신은 (1, 1)에서 (N, M)의 위치까지 이동하려 하는데, 이때 최단 경로로 이동하려 한다. 최단경로는 맵에서 가장 적은 개수의 칸을 지나는 경로를 말하는데, 이때 시작하는 칸과 끝나는 칸도 포함해서 센다.</p>

<p>만약에 이동하는 도중에 한 개의 벽을 부수고 이동하는 것이 좀 더 경로가 짧아진다면, 벽을 한 개 까지 부수고 이동하여도 된다.</p>

<p>한 칸에서 이동할 수 있는 칸은 상하좌우로 인접한 칸이다.</p>

<p>맵이 주어졌을 때, 최단 경로를 구해 내는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫째 줄에 N(1 ≤ N ≤ 1,000), M(1 ≤ M ≤ 1,000)이 주어진다. 다음 N개의 줄에 M개의 숫자로 맵이 주어진다. (1, 1)과 (N, M)은 항상 0이라고 가정하자.</p>

### 출력 

 <p>첫째 줄에 최단 거리를 출력한다. 불가능할 때는 -1을 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static final int[] arx = {-1,1,0,0};
	private static final int[] ary = {0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		int n = Integer.parseInt(st.nextToken());
		int m = Integer.parseInt(st.nextToken());
		// 0: 이동 가능 1: 벽
		int [][] map = new int[n][m];
		for(int i = 0; i < n; i++){
			char[] inputs = br.readLine().toCharArray();
			for(int j = 0; j < m; j++){
				if(inputs[j] == '1') map[i][j] = 1;
			}
		}
		// z좌표 의미 -> 0: 벽 부심 1: 벽 안 부심
		int [][][] record = new int [2][n][m];
		for(int i = 0; i < 2; i++) {
			for(int j = 0; j < n; j++) {
				for(int k = 0; k < m; k++) {
					record[i][j][k] = Integer.MAX_VALUE / 2;
				}
			}
		}
		record[0][0][0] = 0;
		Queue<int[]> queue = new LinkedList<>();
		queue.add(new int[] {0, 0, 0});
		while(!queue.isEmpty()){
			int [] cur = queue.poll();
			int z = cur[0];
			int x = cur[1];
			int y = cur[2];
			for(int i = 0; i < 4; i++){
				int nx = x + arx[i];
				int ny = y + ary[i];
				int nz = z;
				// ArrayOutOfIndex
				if(0 > nx || 0 > ny || n <= nx || m <= ny) continue;
				// 이미 벽을 부셨는데 다음이 벽이라면
				if(z == 1 && map[nx][ny] == 1) continue;
				if(map[nx][ny] == 1 || z == 1) nz = 1;
				if(record[nz][nx][ny] <= record[z][x][y] + 1) continue;
				record[nz][nx][ny] = record[z][x][y] + 1;
				queue.add(new int[] {nz, nx, ny});
			}
		}
		// System.out.println(Arrays.deepToString(record));
		if(record[0][n-1][m-1] == Integer.MAX_VALUE / 2 && record[1][n-1][m-1] == Integer.MAX_VALUE / 2) {
			System.out.println(-1);
			return;
		}
		System.out.println(Math.min(record[0][n-1][m-1], record[1][n-1][m-1]) + 1);
	}
}
/*
[0, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]

[1073741823, 1, 1073741823, 1073741823]
[1073741823, 1, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
[1073741823, 1073741823, 1073741823, 1073741823]
-1
 */
```
