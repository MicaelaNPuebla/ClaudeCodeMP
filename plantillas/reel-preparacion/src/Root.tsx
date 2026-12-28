import {Composition} from 'remotion';
import {Reel} from './Reel';
import {TOTAL} from './tiempos';
export const Root = () => <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={30} width={1080} height={1920} />;
