export interface Game {
    id: number;
    title: string;
    year: number;
    description: string;
    categories: string[];
    img_url: string;
    url?: string;
};

export interface GameForm {
    title: string;
    description: string;
    year: number;
    url: string;
    img_url: string;
    categories: string[];
}