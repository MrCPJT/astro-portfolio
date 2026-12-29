import { getFeed } from "../../app/api/feed";

export const GET = (context) => getFeed(context, "ja");
