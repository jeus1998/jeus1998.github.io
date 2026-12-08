import type { Metadata } from 'next';
import './style.css';

export const metadata: Metadata = {
  title: '마켓 워크벤치',
  description: '업비트와 바이낸스의 현물 시세를 비교합니다.',
};

export default function Layout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="ko"><body>{children}</body></html>;
}
