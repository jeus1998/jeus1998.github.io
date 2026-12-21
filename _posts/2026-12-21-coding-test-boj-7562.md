---
layout: post
title: "나이트의 이동 - 7562"
date: 2026-12-21 15:28:02 +0900
permalink: /coding-test/posts/boj-7562/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver I"]
description: "백준 7562번 문제 풀이 (Silver I)"
coding_test_id: "boj-7562"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/7562.%E2%80%85%EB%82%98%EC%9D%B4%ED%8A%B8%EC%9D%98%E2%80%85%EC%9D%B4%EB%8F%99) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/7562.%E2%80%85%EB%82%98%EC%9D%B4%ED%8A%B8%EC%9D%98%E2%80%85%EC%9D%B4%EB%8F%99/%EB%82%98%EC%9D%B4%ED%8A%B8%EC%9D%98%E2%80%85%EC%9D%B4%EB%8F%99.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>체스판 위에 한 나이트가 놓여져 있다. 나이트가 한 번에 이동할 수 있는 칸은 아래 그림에 나와있다. 나이트가 이동하려고 하는 칸이 주어진다. 나이트는 몇 번 움직이면 이 칸으로 이동할 수 있을까?</p>

<p><img alt="" src="https://acmicpc.net/upload/images/knight.png" style="height:172px; width:175px"></p>

### 입력 

 <p>입력의 첫째 줄에는 테스트 케이스의 개수가 주어진다.</p>

<p>각 테스트 케이스는 세 줄로 이루어져 있다. 첫째 줄에는 체스판의 한 변의 길이 l(4 ≤&nbsp;l ≤ 300)이 주어진다. 체스판의 크기는 l × l이다. 체스판의 각 칸은 두 수의 쌍 {0, ..., l-1} × {0, ..., l-1}로 나타낼 수 있다. 둘째 줄과 셋째 줄에는 나이트가 현재 있는 칸, 나이트가 이동하려고 하는 칸이 주어진다.</p>

### 출력 

 <p>각 테스트 케이스마다 나이트가 최소 몇 번만에 이동할 수 있는지 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static final int [] arx = {-1,-2,-2,-1,1,2,2,1};
	private static final int [] ary = {-2,-1,1,2,-2,-1,1,2};
	public static void main(String[] args) throws IOException {
		var br = new  BufferedReader(new InputStreamReader(System.in));
		int t = Integer.parseInt(br.readLine()); // 테스트케이스 개수
		StringBuilder sb = new StringBuilder();
		for(int i = 0; i < t; i++) {
			int n = Integer.parseInt(br.readLine()); // 체스판의 크기
			int [][] map = new int [n][n];
			var st = new StringTokenizer(br.readLine());
			int sx = Integer.parseInt(st.nextToken()); // 시작 좌표
			int sy = Integer.parseInt(st.nextToken());
			st = new StringTokenizer(br.readLine());
			int ex = Integer.parseInt(st.nextToken()); // 도착 좌표
			int ey = Integer.parseInt(st.nextToken());
			Queue<int[]> queue = new LinkedList<>();
			queue.add(new int[] {sx, sy});
			while(!queue.isEmpty()) {
				int [] cur = queue.poll();
				int x = cur[0];
				int y = cur[1];
				for(int j = 0; j < 8; j++) {
					int nx = x + arx[j];
					int ny = y + ary[j];
					if(0 > nx || 0 > ny || n <= nx || n <= ny) continue;
					if(nx == sx && ny == sy) continue;
					if(map[nx][ny] != 0) continue;
					map[nx][ny] = map[x][y] + 1;
					queue.add(new int[] {nx, ny});
				}
			}
			sb.append(map[ex][ey]).append("\n");
		}
		System.out.println(sb);
	}
}
```
