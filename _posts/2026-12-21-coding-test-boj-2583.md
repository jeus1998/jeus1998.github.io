---
layout: post
title: "영역 구하기 - 2583"
date: 2026-12-21 23:58:33 +0900
permalink: /coding-test/posts/boj-2583/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver I"]
description: "백준 2583번 문제 풀이 (Silver I)"
coding_test_id: "boj-2583"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/2583.%E2%80%85%EC%98%81%EC%97%AD%E2%80%85%EA%B5%AC%ED%95%98%EA%B8%B0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/2583.%E2%80%85%EC%98%81%EC%97%AD%E2%80%85%EA%B5%AC%ED%95%98%EA%B8%B0/%EC%98%81%EC%97%AD%E2%80%85%EA%B5%AC%ED%95%98%EA%B8%B0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>눈금의 간격이 1인 M×N(M,N≤100)크기의 모눈종이가 있다. 이 모눈종이 위에 눈금에 맞추어 K개의 직사각형을 그릴 때, 이들 K개의 직사각형의 내부를 제외한 나머지 부분이 몇 개의 분리된 영역으로 나누어진다.</p>

<p>예를 들어 M=5, N=7 인 모눈종이 위에 &lt;그림 1&gt;과 같이 직사각형 3개를 그렸다면, 그 나머지 영역은 &lt;그림 2&gt;와 같이 3개의 분리된 영역으로 나누어지게 된다.</p>

<p style="text-align: center;"><img alt="" src="https://acmicpc.net/upload/images/zzJD2aQyF5Rm4IlOt.png" style="height:224px; width:589px"></p>

<p>&lt;그림 2&gt;와 같이 분리된 세 영역의 넓이는 각각 1, 7, 13이 된다.</p>

<p>M, N과 K 그리고 K개의 직사각형의 좌표가 주어질 때, K개의 직사각형 내부를 제외한 나머지 부분이 몇 개의 분리된 영역으로 나누어지는지, 그리고 분리된 각 영역의 넓이가 얼마인지를 구하여 이를 출력하는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫째 줄에 M과 N, 그리고 K가 빈칸을 사이에 두고 차례로 주어진다. M, N, K는 모두 100 이하의 자연수이다. 둘째 줄부터 K개의 줄에는 한 줄에 하나씩 직사각형의 왼쪽 아래 꼭짓점의 x, y좌표값과 오른쪽 위 꼭짓점의 x, y좌표값이 빈칸을 사이에 두고 차례로 주어진다. 모눈종이의 왼쪽 아래 꼭짓점의 좌표는 (0,0)이고, 오른쪽 위 꼭짓점의 좌표는(N,M)이다. 입력되는 K개의 직사각형들이 모눈종이 전체를 채우는 경우는 없다.</p>

### 출력 

 <p>첫째 줄에 분리되어 나누어지는 영역의 개수를 출력한다. 둘째 줄에는 각 영역의 넓이를 오름차순으로 정렬하여 빈칸을 사이에 두고 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static final int [] arx = {-1,1,0,0};
	private static final int [] ary = {0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		int n = Integer.parseInt(st.nextToken());
		int m = Integer.parseInt(st.nextToken());
		int c = Integer.parseInt(st.nextToken()); // 직사각형의 개수
		int [][] map = new int[n][m];
		for(int i = 0; i < c; i++) {
			st = new StringTokenizer(br.readLine());
			int sy = Integer.parseInt(st.nextToken());
			int sx = Integer.parseInt(st.nextToken());
			int ey = Integer.parseInt(st.nextToken());
			int ex = Integer.parseInt(st.nextToken());
			for(int j = sx; j < ex; j++) {
				for(int k = sy; k < ey; k++) {
					map[j][k] = 1;
				}
			}
		}
		ArrayList<Integer> list = new ArrayList<>(); // 넓이를 담을 리스트
		for(int i = 0; i < n; i++) {
			for(int j = 0; j < m; j++) {
				if(map[i][j] != 0) continue;
				map[i][j] = -1;
				int count = 1;
				Queue<int[]> queue = new LinkedList<>();
				queue.add(new int[] {i, j});
				while(!queue.isEmpty()) {
					int [] cur = queue.poll();
					for(int k = 0; k < 4; k++) {
						int nx = cur[0] + arx[k];
						int ny = cur[1] + ary[k];
						if(nx < 0 || ny < 0 || nx >= n || ny >= m) continue;
						if(map[nx][ny] != 0) continue;
						map[nx][ny] = -1;
						count++;
						queue.add(new int[] {nx, ny});
					}
				}
				list.add(count);
			}
		}
		Collections.sort(list);
		StringBuilder sb = new StringBuilder();
		sb.append(list.size()).append("\n");
		for (Integer integer : list) {
			sb.append(integer).append(" ");
		}
		System.out.println(sb);
	}
}
```
